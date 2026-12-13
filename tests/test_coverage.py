import app
from fixture_db import DatabaseTest


class CoverageTest(DatabaseTest):
    def test_coverage(self):
        before = app.workspace()
        app.save_plan(1119, app.Plan(owner='Maya Shah', revision=0, note='Review invoice'))
        self.assertIn(('Billing', 15, 1, 14), self.report('coverage'))
        self.assertIn(('Technical support', 0, 0, 0), self.report('coverage'))
        self.assertEqual(before['daily'], app.workspace()['daily'])
