# tests/integration/test_sql_repository_optional.py
import importlib.util
import os
import unittest
from datetime import datetime, timedelta, timezone

SQLALCHEMY_AVAILABLE = importlib.util.find_spec("sqlalchemy") is not None

if SQLALCHEMY_AVAILABLE:
    from sqlalchemy import create_engine, func, select
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.pool import StaticPool

    from industrial_task_service.domain import (
        InspectionTask,
        TaskStatus,
    )
    from industrial_task_service.persistence.models import Base, TaskEventRow, TaskRow
    from industrial_task_service.persistence.sql_repository import SqlTaskRepository


@unittest.skipUnless(
    SQLALCHEMY_AVAILABLE,
    "SQLAlchemy is not installed; database contract remains unverified",
)
class SqlRepositoryOptionalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        database_url = os.environ.get(
            "DATABASE_URL",
            "sqlite+pysqlite:///:memory:",
        )
        if database_url.startswith("sqlite"):
            cls.engine = create_engine(
                database_url,
                connect_args={"check_same_thread": False},
                poolclass=StaticPool,
            )
        else:
            cls.engine = create_engine(database_url)
        cls.factory = sessionmaker(cls.engine, expire_on_commit=False)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.engine.dispose()

    def setUp(self) -> None:
        Base.metadata.drop_all(self.engine)
        Base.metadata.create_all(self.engine)

    def make_task(self) -> InspectionTask:
        created_at = datetime.now(timezone.utc)
        return InspectionTask(
            workstation_id="ws-01",
            created_at=created_at,
            deadline=created_at + timedelta(hours=1),
        )

    def test_transition_commits_update_and_event_together(self) -> None:
        repo = SqlTaskRepository(self.factory)
        task = self.make_task()
        repo.create(task)
        updated, event = task.transition_to(
            TaskStatus.APPROVED,
            task.created_at + timedelta(minutes=1),
        )
        repo.save_transition(updated, event)
        self.assertEqual(repo.get(task.task_id).status, TaskStatus.APPROVED)
        self.assertEqual(repo.list_events(task.task_id), (event,))
        with self.engine.connect() as connection:
            task_count = connection.scalar(select(func.count()).select_from(TaskRow))
            event_count = connection.scalar(
                select(func.count()).select_from(TaskEventRow)
            )
        self.assertEqual((task_count, event_count), (1, 1))

    def test_event_failure_rolls_back_status_and_event(self) -> None:
        def fail_before_event() -> None:
            raise RuntimeError("event insert failed")

        repo = SqlTaskRepository(
            self.factory,
            before_event_insert=fail_before_event,
        )
        task = self.make_task()
        repo.create(task)
        updated, event = task.transition_to(
            TaskStatus.APPROVED,
            task.created_at + timedelta(minutes=1),
        )
        with self.assertRaisesRegex(RuntimeError, "event insert failed"):
            repo.save_transition(updated, event)
        self.assertEqual(repo.get(task.task_id).status, TaskStatus.PENDING)
        self.assertEqual(repo.list_events(task.task_id), ())
        with self.engine.connect() as connection:
            task_count = connection.scalar(select(func.count()).select_from(TaskRow))
            event_count = connection.scalar(
                select(func.count()).select_from(TaskEventRow)
            )
        self.assertEqual((task_count, event_count), (1, 0))


if __name__ == "__main__":
    unittest.main()