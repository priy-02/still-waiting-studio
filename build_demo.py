"""Export only freshly seeded synthetic tickets. Never open the user's runtime DB."""
import json
import shutil
import tempfile
from pathlib import Path

import app


def build(destination):
    destination.mkdir(parents=True, exist_ok=True)
    original = app.DB
    try:
        with tempfile.TemporaryDirectory() as folder:
            app.DB = Path(folder) / 'export.sqlite3'
            app.initialize()
            workspace = app.workspace()
            tickets = {r['ticket']: app.get_case(r['ticket']) for r in workspace['queue']}
    finally:
        app.DB = original
    data = dict(workspace=workspace, tickets=tickets)
    (destination / 'snapshot.json').write_text(json.dumps(data), encoding='utf-8')
    shutil.copy(app.ROOT/'web/style.css', destination)
    shutil.copy(app.ROOT/'demo/adapter.js', destination)
    html = (app.ROOT/'web/index.html').read_text(encoding='utf-8')
    html = html.replace('<script defer', '<script defer src="/adapter.js"></script><script defer')
    html = html.replace('Saved in this workspace', 'Saved in this browser only')
    html = html.replace('Priyanka Vegu', 'Demo analyst').replace('>PV<', '>SW<')
    (destination/'index.html').write_text(html, encoding='utf-8')
    js = (app.ROOT/'web/studio.js').read_text(encoding='utf-8')
    start, end = js.index('async function api('), js.index('async function load(')
    (destination/'studio.js').write_text(js[:start] + 'const api = demoRequest;\n' + js[end:], encoding='utf-8')


if __name__ == '__main__':
    build(app.ROOT/'dist')
