import app
from fixture_db import DatabaseTest


class AgingTest(DatabaseTest):
    def test_aging(self):
        bands = self.report('age_bands')
        actual = {team: sum(values) for team, *values in bands}
        self.assertEqual(actual, {'Billing': 15, 'Account access': 2})
        self.assertEqual(len(self.report('oldest')), sum(actual.values()))
