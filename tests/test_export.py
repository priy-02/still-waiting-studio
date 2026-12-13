import app
from fixture_db import DatabaseTest


class ExportTest(DatabaseTest):
    def test_export(self):
        import build_demo
        import json
        app.save_plan(1119, app.Plan(owner='Maya Shah', revision=0, note='private test marker'))
        folder = app.DB.parent/'demo'
        build_demo.build(folder)
        raw = (folder/'snapshot.json').read_text()
        self.assertNotIn('private test marker', raw)
        self.assertEqual(len(json.loads(raw)['tickets']), 17)
        self.assertEqual(app.get_case(1119)['plan']['revision'], 1)
