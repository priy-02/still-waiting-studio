import app
from fixture_db import DatabaseTest


class MovementTest(DatabaseTest):
    def test_movement(self):
        movement = self.report('movement')
        self.assertEqual(movement[0], ('Billing', 21, 11, 19, 13))
        self.assertEqual([sum(r[i] for r in movement) for i in range(1, 5)], [49, 16, 53, 12])
