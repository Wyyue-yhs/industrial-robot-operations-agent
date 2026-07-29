
from datetime import datetime
from uuid import UUID

from .domain import InspectionTask, TaskEvent, TaskStatus
from .errors import RepositoryFailure, TaskError
from .repository import TaskRepository

class TaskService:
    def __init__(self, repository: TaskRepository) -> None:
        self._repository = repository

    def register(self, task: InspectionTask) -> None:
        try:
            self._repository.create(task)
        except TaskError:
            raise
        except Exception as e:
            raise RepositoryFailure(task.task_id) from e



    def get(self, task_id: UUID) -> InspectionTask:
        try:
            return self._repository.get(task_id)
        except TaskError:
            raise
        except Exception as e:
            raise RepositoryFailure(task_id) from e


    def transition(
        self,
        task_id: UUID,
        target: TaskStatus,
        occurred_at: datetime,
    ) -> tuple[InspectionTask, TaskEvent]:
       task = self.get(task_id)
       update,event = task.transition_to(target, occurred_at)
       try:
        # self._repository.save_transition(update[0],update[1])
          self._repository.save_transition(update, event)
       except TaskError:
           raise
       except Exception as e:
           raise RepositoryFailure(task.task_id) from e

       return update,event
