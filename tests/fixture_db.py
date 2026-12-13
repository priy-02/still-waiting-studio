from contextlib import closing
from pathlib import Path
import tempfile
import unittest

import app


class DatabaseTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(setattr, app, 'DB', app.DB)
        app.DB = Path(folder.name)/'test.db'
        app.initialize()

    def rows(self, sql):
        with closing(app.connect()) as db:
            return list(map(tuple, db.execute(sql)))

    def report(self, name):
        return self.rows((app.ROOT/'reports'/(name+'.sql')).read_text(encoding='utf-8'))
