
from typing import Protocol, runtime_checkable
from uuid import UUID

from .domain import InspectionTask, TaskEvent
from .errors import DuplicateTask, TaskNotFound, TaskConflict




@runtime_checkable
class TaskRepository(Protocol):
    def create(self, task: InspectionTask) -> None:
        raise RuntimeError("Protocol declaration is not a runtime implementation")

    def get(self, task_id: UUID) -> InspectionTask:
        raise RuntimeError("Protocol declaration is not a runtime implementation")

    def save_transition(
        self,
        task: InspectionTask,
        event: TaskEvent,
    ) -> None:
        raise RuntimeError("Protocol declaration is not a runtime implementation")

    def list_events(self, task_id: UUID) -> tuple[TaskEvent, ...]:
        raise RuntimeError("Protocol declaration is not a runtime implementation")

class InMemoryTaskRepository:
    def __init__(self) -> None:
        self._items: dict[UUID, InspectionTask] = {}
        self._events: dict[UUID, list[TaskEvent]] = {}

    def create(self, task: InspectionTask) -> None:
        if  task.task_id in self._items:
            raise DuplicateTask(task.task_id)
        self._items[task.task_id] = task
        self._events[task.task_id] = []

    def get(self, task_id: UUID) -> InspectionTask:
        try:
            return self._items[task_id]
        except KeyError as e:
            raise TaskNotFound(task_id) from e


    def save_transition(self, task: InspectionTask, event: TaskEvent) -> None:
        try:
            self._items[task.task_id]
        except KeyError as exc:
            raise TaskNotFound(str(task.task_id)) from exc

        if(task.task_id !=event.task_id
           or self.get(task.task_id).status!=event.from_status
           or task.status!=event.to_status):
            raise TaskConflict(task.task_id)
        self._items[task.task_id] = task
        self._events[task.task_id].append(event)

    def list_events(self, task_id: UUID) -> tuple[TaskEvent, ...]:
        try:
            event_list = self._events[task_id]
            return tuple(event_list)
        except KeyError as e:
            raise TaskNotFound(task_id) from e
