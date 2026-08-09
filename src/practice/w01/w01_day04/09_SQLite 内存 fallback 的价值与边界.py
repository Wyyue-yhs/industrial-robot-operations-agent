import sqlite3

connection = sqlite3.connect(":memory:")
connection.execute("create table task (task_id text primary key, status text not null)")
connection.execute("insert into task values (?, ?)", ("T-1", "PENDING"))
print(connection.execute("select status from task").fetchone()[0])
connection.close()


import sqlite3

connection = sqlite3.connect(":memory:")
connection.execute("create table task (task_id text unique)")
connection.execute("insert into task values (?)", ("T-1",))
try:
    connection.execute("insert into task values (?)", ("T-1",))
except sqlite3.IntegrityError:
    print("duplicate rejected by SQLite")
finally:
    connection.close()







import sqlite3
import unittest


class SQLiteTransactionTest(unittest.TestCase):
    def test_rollback_removes_partial_event(self) -> None:
        connection = sqlite3.connect(":memory:")
        self.addCleanup(connection.close)
        connection.execute("create table task (task_id text primary key, status text)")
        connection.execute("create table event (event_id text primary key, task_id text)")
        connection.execute("insert into task values ('T-1', 'PENDING')")
        connection.commit()

        with self.assertRaisesRegex(RuntimeError, "injected"):
            with connection:
                connection.execute(
                    "update task set status = 'APPROVED' where task_id = 'T-1'"
                )
                raise RuntimeError("injected before event")

        status = connection.execute(
            "select status from task where task_id = 'T-1'"
        ).fetchone()[0]
        count = connection.execute("select count(*) from event").fetchone()[0]
        self.assertEqual((status, count), ("PENDING", 0))


if __name__ == "__main__":
    unittest.main(verbosity=2)