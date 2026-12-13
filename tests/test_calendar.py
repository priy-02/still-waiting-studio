import app
from fixture_db import DatabaseTest


class CalendarTest(DatabaseTest):
    def test_calendar(self):
        for team, days, span in self.rows("""SELECT team, COUNT(DISTINCT day),
                julianday(MAX(day))-julianday(MIN(day)) FROM backlog GROUP BY team"""):
            self.assertIn(team, app.TEAMS)
            self.assertEqual((days, span), (56, 55))
        self.assertEqual(len(self.report('weekly_change')), 24)
