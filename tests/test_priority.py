import app
from fixture_db import DatabaseTest


class PriorityTest(DatabaseTest):
    def test_priority(self):
        queue = app.workspace()['queue']
        self.assertEqual([r['ticket'] for r in queue[:2]], [1119, 1191])
        self.assertEqual(queue[0]['last_customer'], queue[1]['last_customer'])
        self.assertTrue(all(r['last_customer'] and r['status'] != 'closed' for r in queue))
