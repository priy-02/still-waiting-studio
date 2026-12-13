import app
from fixture_db import DatabaseTest


class DedupTest(DatabaseTest):
    def test_dedup(self):
        counts = self.report('import_quality')
        self.assertEqual([sum(row[i] for row in counts) for i in (1, 2, 3)], [1984, 1919, 65])
        self.assertEqual(self.rows('SELECT COUNT(DISTINCT ticket) FROM clean_events'), [(420,)])
