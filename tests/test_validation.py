import app
from fixture_db import DatabaseTest


class ValidationTest(DatabaseTest):
    def test_validation(self):
        plan = dict(owner='Maya Shah', note='  ABC  ', revision=0)
        self.assertEqual(app.Plan(**plan).note, 'ABC')
        for override in [dict(owner='unknown'), dict(revision=-1), dict(note=' X '), dict(note='x'*501)]:
            with self.subTest(override=override), self.assertRaises(ValueError):
                app.Plan(**{**plan, **override})
