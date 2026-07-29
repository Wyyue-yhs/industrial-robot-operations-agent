
from datetime import datetime, timedelta
import unittest
from uuid import UUID

from industrial_task_service.domain import (
    InspectionTask,
    TaskEvent,
    TaskStatus,
)
from industrial_task_service.errors import RepositoryFailure
from industrial_task_service.repository import InMemoryTaskRepository
from industrial_task_service.service import TaskService

NOW = datetime.fromisoformat("2026-07-29T09:00:00+00:00")

def make_task() -> InspectionTask:
    return InspectionTask("ST-05", NOW + timedelta(hours=2), NOW)

class FailingRepository:
    def create(self, task: InspectionTask) -> None:
        raise OSError("disk unavailable")

    def get(self, task_id: UUID) -> InspectionTask:
        raise OSError("disk unavailable")

    def save_transition(
        self,
        task: InspectionTask,
        event: TaskEvent,
    ) -> None:
        raise OSError("disk unavailable")

    def list_events(self, task_id: UUID) -> tuple[TaskEvent, ...]:
        raise OSError("disk unavailable")

class RecordingRepository:
    def __init__(self) -> None:
        self.inner = InMemoryTaskRepository()
        self.calls: list[str] = []

    def create(self, task: InspectionTask) -> None:
        self.calls.append("create")
        self.inner.create(task)

    def get(self, task_id: UUID) -> InspectionTask:
        self.calls.append("get")
        return self.inner.get(task_id)

    def save_transition(
        self,
        task: InspectionTask,
        event: TaskEvent,
    ) -> None:
        self.calls.append("save_transition")
        self.inner.save_transition(task, event)

    def list_events(self, task_id: UUID) -> tuple[TaskEvent, ...]:
        self.calls.append("list_events")
        return self.inner.list_events(task_id)

class TestTaskService(unittest.TestCase):
    def test_transition_saves_task_and_event(self) -> None:
        repository = InMemoryTaskRepository()
        service = TaskService(repository)
        task = make_task()
        service.register(task)
        updated, event = service.transition(
            task.task_id,
            TaskStatus.APPROVED,
            NOW + timedelta(minutes=1),
        )
        self.assertIs(updated.status, TaskStatus.APPROVED)
        self.assertEqual(repository.get(task.task_id), updated)
        self.assertEqual(repository.list_events(task.task_id), (event,))

    def test_unknown_error_is_wrapped(self) -> None:
        service = TaskService(FailingRepository())
        with self.assertRaises(RepositoryFailure) as caught:
            service.register(make_task())
        self.assertIsInstance(caught.exception.__cause__, OSError)

    def test_structural_substitute_requires_no_inheritance(self) -> None:
        repository = RecordingRepository()
        service = TaskService(repository)
        task = make_task()
        service.register(task)
        self.assertEqual(service.get(task.task_id), task)
        self.assertEqual(repository.calls, ["create", "get"])

    def test_illegal_domain_transition_is_not_relabelled(self) -> None:
        repository = InMemoryTaskRepository()
        service = TaskService(repository)
        task = make_task()
        service.register(task)
        with self.assertRaisesRegex(ValueError, "illegal transition"):
            service.transition(
                task.task_id,
                TaskStatus.RUNNING,
                NOW + timedelta(minutes=1),
            )

if __name__ == "__main__":
    unittest.main()