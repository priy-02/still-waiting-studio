'use strict';
const el = id => document.getElementById(id);
const state = {workspace:null, ticket:null, request:0, version:0};
const escapeHTML = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const option = value => '<option>'+escapeHTML(value)+'</option>';
const asDate = stamp => new Date(stamp.replace(' ','T')+'Z');
const shortDate = day => new Intl.DateTimeFormat('en-GB',{day:'numeric',month:'short',timeZone:'UTC'}).format(asDate(day+' 00:00:00'));
const waitHours = stamp => Math.floor((asDate(state.workspace.as_of)-asDate(stamp))/3600000);
const byTeam = row => el('team').value==='All teams'||row.team===el('team').value;
async function api(url, options) {
  const response = await fetch(url, options);
  if (!response.ok) {
    const body = await response.json().catch(()=>({}));
    throw new Error(typeof body.detail==='string'?body.detail:'Request failed. Check the fields and try again.');
  }
  return response.json();
}
async function load() {
  try {
    state.workspace=await api('/api/workspace');
    el('team').innerHTML=['All teams',...state.workspace.teams].map(option).join('');
    el('team').disabled=false;
    el('notice').hidden=true;
    el('dashboard').hidden=false;
    el('queue').hidden=false;
    render();
  } catch {
    el('notice').textContent='Could not load the workspace. Refresh the page after the local server starts.';
  }
}
function totals() {
  const dates=new Map();
  for(const row of state.workspace.daily.filter(byTeam)) {
    if(!dates.has(row.day)) dates.set(row.day,{day:row.day,opened:0,reopened:0,closed:0,open_at_end:0});
    const item=dates.get(row.day);
    for(const key of ['opened','reopened','closed','open_at_end']) item[key]+=row[key];
  }
  return [...dates.values()];
}
function renderChart(days) {
  const visible=days.slice(-Number(el('range').value));
  const top=Math.max(5,Math.ceil(Math.max(...visible.map(r=>r.open_at_end))/5)*5);
  const points=visible.map((r,i)=>[32+520*i/(visible.length-1),135-115*r.open_at_end/top]);
  const path=points.map(([x,y],i)=>(i?'L':'M')+x.toFixed(2)+' '+y.toFixed(2)).join(' ');
  const grid=[0,.5,1].map(f=>'<path d="M32 '+(135-f*115)+' H552" stroke="#e0e7df" stroke-dasharray="3 4"/><text x="0" y="'+(139-f*115)+'" font-size="11" fill="#516b5b">'+(top*f)+'</text>').join('');
  el('chart').innerHTML='<svg viewBox="0 0 562 145" role="img" aria-label="Open backlog trend. Exact values in the daily counts table."><defs><linearGradient id="wash" x2="0" y2="1"><stop stop-color="#a9ce91"/><stop offset="1" stop-color="#ecf2e4" stop-opacity=".2"/></linearGradient></defs>'+grid+'<path d="'+path+' L552 135 L32 135 Z" fill="url(#wash)"/><path class="curve" pathLength="1" d="'+path+'" stroke="#257452" fill="none" stroke-width="3" stroke-linejoin="round"/></svg>';
  el('firstDay').textContent=shortDate(visible[0].day);
  el('daily').innerHTML=visible.map(r=>'<tr>'+[shortDate(r.day),r.opened,r.reopened,r.closed,r.open_at_end].map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('');
}
function renderQueue() {
  const query=el('search').value.toLowerCase().trim();
  const planFilter=el('status').value;
  const filtered=state.workspace.queue.filter(byTeam).filter(r=>{
    if(planFilter==='Planned'&&!r.owner || planFilter==='Needs plan'&&r.owner) return false;
    return [r.customer,r.subject,'#'+r.ticket,r.team,r.owner||''].join(' ').toLowerCase().includes(query);
  });
  el('count').textContent=filtered.length+' tickets';
  el('cases').innerHTML=filtered.map(r=>'<button class="ticket" data-ticket="'+r.ticket+'"><span class="avatar">'+escapeHTML(r.customer[0])+'</span><span><strong>'+escapeHTML(r.subject)+'</strong><small>#'+r.ticket+' · '+escapeHTML(r.customer)+' · '+escapeHTML(r.team)+'</small></span><span><em>'+waitHours(r.last_customer)+'h waiting</em><small>'+escapeHTML(r.owner||'Needs plan')+'</small></span><span aria-hidden="true">›</span></button>').join('')||'<p class="empty">No tickets match these filters.</p>';
}
function render() {
  const days=totals(), end=days[days.length-1].open_at_end, start=days[days.length-8].open_at_end;
  const change=end-start, queue=state.workspace.queue.filter(byTeam);
  el('open').textContent=end;
  el('waiting').textContent=queue.length;
  el('planned').textContent=queue.filter(r=>r.owner).length;
  el('delta').textContent=(change>0?'+':'')+change+' versus 22 Nov';
  const sum=field=>days.slice(-7).reduce((s,r)=>s+r[field],0);
  const allTeams=el('team').value==='All teams';
  const teamChanges=state.workspace.teams.map(team=>{
    const history=state.workspace.daily.filter(r=>r.team===team);
    const before=history[history.length-8].open_at_end, after=history[history.length-1].open_at_end;
    return {team,before,after,change:after-before};
  }).sort((a,b)=>b.change-a.change);
  el('headline').textContent=allTeams && teamChanges[0].change>0?teamChanges[0].team+' drove the increase.':(change===0?'Backlog held steady.':change>0?'More tickets stayed open.':'The backlog fell.');
  el('finding').textContent=allTeams?teamChanges.map(t=>t.team+(t.change===0?' held at '+t.after:t.change>0?' rose from '+t.before+' to '+t.after:' fell from '+t.before+' to '+t.after)).join('. ')+'.':el('team').value+' started the week with '+start+' open tickets and finished with '+end+'.';
  el('equation').textContent=sum('opened')+' new + '+sum('reopened')+' reopened − '+sum('closed')+' closed';
  renderChart(days);renderQueue();
}
function showCase(r) {
  state.ticket=r.ticket;
  state.version=r.plan?r.plan.revision:0;
  el('caseId').textContent='TICKET / '+r.ticket;
  const history=r.events.map(e=>'<li>'+escapeHTML(e.kind)+'<time>'+escapeHTML(e.event_time)+' UTC</time></li>').join('');
  const activity=r.activity.map(a=>'<li><b>'+escapeHTML(a.owner)+'</b> · revision '+a.revision+'<div>'+escapeHTML(a.note)+'</div><time>'+escapeHTML(a.saved_at)+'</time></li>').join('');
  el('caseBody').innerHTML='<h2 id="caseTitle">'+escapeHTML(r.subject)+'</h2><p class="case-sub">'+escapeHTML(r.customer)+' · '+escapeHTML(r.team)+' · '+escapeHTML(r.status)+'</p><h3>Customer timeline</h3><ol>'+history+'</ol><h3>Follow-up plan</h3><form id="plan"><label>Responsible teammate<select id="owner" required><option value="">Select teammate</option>'+state.workspace.agents.map(option).join('')+'</select></label><label>Next action<textarea id="note" required minlength="3" maxlength="500" placeholder="What should this teammate check next?"></textarea></label><button class="save" id="save">Save plan</button><p class="error" id="formError" role="status"></p></form><h3>Plan history</h3>'+(activity?'<ol>'+activity+'</ol>':'<p class="case-sub">No follow-up plan saved yet.</p>');
  if(r.plan){el('owner').value=r.plan.owner;el('note').value=r.plan.note;}
  el('plan').onsubmit=savePlan;
}
async function openCase(ticket) {
  const request=++state.request;
  state.ticket=ticket;
  el('caseId').textContent='TICKET / '+ticket;
  el('caseBody').innerHTML='<h2 id="caseTitle">Loading ticket…</h2>';
  if(!el('drawer').open) el('drawer').showModal();
  try {
    const result=await api('/api/tickets/'+ticket);
    if(request===state.request) showCase(result);
  } catch(error) {
    if(request===state.request) el('caseBody').textContent=error.message;
  }
}
let toastTimer;
async function savePlan(event) {
  event.preventDefault();
  const request=state.request, ticket=state.ticket;
  const body={owner:el('owner').value,note:el('note').value.trim(),revision:state.version};
  if(body.note.length<3){el('formError').textContent='Enter at least three characters.';return;}
  el('save').disabled=true;
  try {
    const result=await api('/api/tickets/'+ticket+'/plan',{method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
    const item=state.workspace.queue.find(r=>r.ticket===ticket);
    if(item && item.revision<result.plan.revision) Object.assign(item,result.plan);
    render();
    if(request===state.request) {showCase(result);el('save').focus();el('formError').textContent='Plan saved.';}
    el('toast').textContent='Follow-up saved for #'+ticket;
    clearTimeout(toastTimer);toastTimer=setTimeout(()=>el('toast').textContent='',3200);
  } catch(error) {
    if(request===state.request){el('formError').textContent=error.message;el('save').disabled=false;}
  }
}
el('team').onchange=render;
el('range').onchange=()=>renderChart(totals());
el('search').oninput=renderQueue;
el('status').onchange=renderQueue;
el('cases').onclick=e=>{const row=e.target.closest('[data-ticket]');if(row)openCase(Number(row.dataset.ticket));};
el('close').onclick=()=>el('drawer').close();
el('drawer').onclose=()=>{state.request++;const row=document.querySelector('[data-ticket="'+state.ticket+'"]');(row||el('search')).focus();};
document.querySelectorAll('nav a').forEach(link=>link.addEventListener('click',()=>{document.querySelectorAll('nav a').forEach(a=>a.classList.toggle('active',a===link));}));
load();
