import app
from fixture_db import DatabaseTest


class BalanceTest(DatabaseTest):
    def test_balance(self):
        results = self.report('balance')
        self.assertEqual(sum(r[1] for r in results), 24)
        self.assertTrue(all(r[-1] == 0 for r in results))
        self.assertEqual(self.rows('SELECT * FROM backlog WHERE open_at_end < 0'), [])
