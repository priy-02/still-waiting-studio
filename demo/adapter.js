'use strict';
// Static preview only. The Python application uses HTTP instead.
const snapshot = fetch('/snapshot.json').then(response => {
  if (!response.ok) throw Error('Could not load the demo dataset.');
  return response.json();
});
async function demoRequest(url, options) {
  const data = await snapshot;
  const read = id => JSON.parse(localStorage.getItem('still-waiting:v1:'+id) || '[]');
  if (url === '/api/workspace') {
    const view = structuredClone(data.workspace);
    for (const item of view.queue) Object.assign(item, read(item.ticket)[0]);
    return view;
  }
  const id = Number(url.split('/')[3]);
  const ticket = data.tickets[id];
  if (!ticket) throw Error('Unknown demo ticket.');
  function open() {
    const activity = read(id);
    if (options?.method === 'PUT') {
      const body = JSON.parse(options.body);
      if (body.revision !== activity.length) throw Error('A newer plan exists. Reopen this ticket.');
      if (!data.workspace.agents.includes(body.owner) || body.note.trim().length < 3 || body.note.length > 500)
        throw Error('Choose a teammate and add a note of 3–500 characters.');
      activity.unshift({...body, revision:activity.length+1, saved_at:new Date().toISOString()});
      localStorage.setItem('still-waiting:v1:'+id, JSON.stringify(activity));
    }
    return {...ticket, plan:activity[0] || null, activity};
  }
  return navigator.locks ? navigator.locks.request('still-waiting:'+id, open) : open();
}
