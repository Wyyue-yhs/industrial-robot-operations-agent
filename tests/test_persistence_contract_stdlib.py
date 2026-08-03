import unittest
from datetime import datetime, timedelta, timezone

from industrial_task_service.domain import (
    InspectionTask,
    TaskEvent,
    TaskStatus,
)
from industrial_task_service.errors import DuplicateTask, TaskConflict
from industrial_task_service.persistence.memory_contract import (
    InMemoryTransactionalTaskRepository,
)


def make_task() -> InspectionTask:
    created_at = datetime.now(timezone.utc)
    return InspectionTask(
        workstation_id="ws-01",
        created_at=created_at,
        deadline=created_at + timedelta(hours=1),
    )


class PersistenceContractTests(unittest.TestCase):
    def test_create_and_get_preserve_domain_task(self) -> None:
        repo = InMemoryTransactionalTaskRepository()
        task = make_task()
        repo.create(task)
        self.assertEqual(repo.get(task.task_id), task)
        self.assertEqual(repo.list_events(task.task_id), ())
        self.assertEqual(repo.counts(), (1, 0))

    def test_transition_commits_task_and_event_together(self) -> None:
        repo = InMemoryTransactionalTaskRepository()
        task = make_task()
        repo.create(task)
        updated, event = task.transition_to(
            TaskStatus.APPROVED,
            task.created_at + timedelta(minutes=1),
        )
        repo.save_transition(updated, event)
        self.assertEqual(repo.get(task.task_id).status, TaskStatus.APPROVED)
        self.assertEqual(repo.list_events(task.task_id), (event,))
        self.assertEqual(repo.counts(), (1, 1))

    def test_inconsistent_event_is_rejected_without_mutation(self) -> None:
        repo = InMemoryTransactionalTaskRepository()
        task = make_task()
        repo.create(task)
        updated, event = task.transition_to(
            TaskStatus.APPROVED,
            task.created_at + timedelta(minutes=1),
        )
        inconsistent = TaskEvent(
            task_id=event.task_id,
            from_status=TaskStatus.RUNNING,
            to_status=event.to_status,
            occurred_at=event.occurred_at,
        )
        with self.assertRaises(TaskConflict):
            repo.save_transition(updated, inconsistent)
        self.assertEqual(repo.get(task.task_id).status, TaskStatus.PENDING)
        self.assertEqual(repo.list_events(task.task_id), ())

    def test_duplicate_task_changes_nothing(self) -> None:
        repo = InMemoryTransactionalTaskRepository()
        task = make_task()
        repo.create(task)
        with self.assertRaises(DuplicateTask):
            repo.create(task)
        self.assertEqual(repo.get(task.task_id), task)
        self.assertEqual(repo.counts(), (1, 0))

    def test_event_failure_rolls_back_status_and_event(self) -> None:
        def fail_before_event() -> None:
            raise RuntimeError("event insert failed")

        repo = InMemoryTransactionalTaskRepository(fail_before_event)
        task = make_task()
        repo.create(task)
        updated, event = task.transition_to(
            TaskStatus.APPROVED,
            task.created_at + timedelta(minutes=1),
        )
        with self.assertRaisesRegex(RuntimeError, "event insert failed"):
            repo.save_transition(updated, event)
        self.assertEqual(repo.get(task.task_id).status, TaskStatus.PENDING)
        self.assertEqual(repo.list_events(task.task_id), ())
        self.assertEqual(repo.counts(), (1, 0))


if __name__ == "__main__":
    unittest.main()