
from datetime import datetime, timedelta
import unittest
from uuid import uuid4

from industrial_task_service.domain import (
    InspectionTask,
    TaskStatus,
)
from industrial_task_service.errors import (
    DuplicateTask,
    TaskConflict,
    TaskNotFound,
)
from industrial_task_service.repository import (
    InMemoryTaskRepository,
    TaskRepository,
)

NOW = datetime.fromisoformat("2026-07-29T09:00:00+00:00")

def make_task() -> InspectionTask:
    return InspectionTask("ST-03", NOW + timedelta(hours=2), NOW)

class TestInMemoryTaskRepository(unittest.TestCase):
    def test_structurally_satisfies_protocol(self) -> None:
        self.assertIsInstance(InMemoryTaskRepository(), TaskRepository)

    def test_create_and_get(self) -> None:
        repository = InMemoryTaskRepository()
        task = make_task()
        repository.create(task)
        self.assertEqual(repository.get(task.task_id), task)

    def test_duplicate_is_stable_error(self) -> None:
        repository = InMemoryTaskRepository()
        task = make_task()
        repository.create(task)
        with self.assertRaises(DuplicateTask):
            repository.create(task)

    def test_missing_id_preserves_cause(self) -> None:
        with self.assertRaises(TaskNotFound) as caught:
            InMemoryTaskRepository().get(uuid4())
        self.assertIsInstance(caught.exception.__cause__, KeyError)

    def test_stale_transition_is_rejected(self) -> None:
        repository = InMemoryTaskRepository()
        original = make_task()
        repository.create(original)
        approved, approved_event = original.transition_to(
            TaskStatus.APPROVED, NOW + timedelta(minutes=1)
        )
        repository.save_transition(approved, approved_event)
        cancelled, stale_event = original.transition_to(
            TaskStatus.CANCELLED, NOW + timedelta(minutes=2)
        )
        with self.assertRaises(TaskConflict):
            repository.save_transition(cancelled, stale_event)

    def test_event_result_is_immutable_tuple(self) -> None:
        repository = InMemoryTaskRepository()
        original = make_task()
        repository.create(original)
        approved, event = original.transition_to(
            TaskStatus.APPROVED, NOW + timedelta(minutes=1)
        )
        repository.save_transition(approved, event)
        events = repository.list_events(original.task_id)
        self.assertIsInstance(events, tuple)
        self.assertEqual(events, (event,))

if __name__ == "__main__":
    unittest.main()