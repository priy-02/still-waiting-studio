import app
from fixture_db import DatabaseTest


class RollbackTest(DatabaseTest):
    def test_rollback(self):
        with app.connect() as db:
            db.execute("""CREATE TRIGGER reject_history BEFORE INSERT ON plan_history
                        BEGIN SELECT RAISE(ABORT, 'test failure'); END""")
        with self.assertRaises(app.sqlite3.IntegrityError):
            app.save_plan(1119, app.Plan(owner='Maya Shah', revision=0, note='Review invoice'))
        self.assertIsNone(app.get_case(1119)['plan'])
