import app
from fixture_db import DatabaseTest


class HandoffTest(DatabaseTest):
    def test_handoff(self):
        for revision, owner in enumerate(app.AGENTS[:2]):
            app.save_plan(1119, app.Plan(owner=owner, revision=revision, note='Verify refund'))
        self.assertEqual(self.report('handoffs')[0][-2:], ('Ishan Rao', 'Maya Shah'))
        self.assertEqual(self.report('workload')[0][:3], ('Ishan Rao', 'Billing', 1))
        self.assertEqual(self.report('integrity'), [])
