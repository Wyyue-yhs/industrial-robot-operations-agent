from typing import Callable
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import sessionmaker, Session

from industrial_task_service.domain import InspectionTask, TaskEvent
from industrial_task_service.errors import DuplicateTask, TaskNotFound, TaskConflict
from industrial_task_service.persistence.mappers import to_task_row, to_domain, to_event_row, to_event_domain
from industrial_task_service.persistence.models import TaskRow, TaskEventRow


class SqlTaskRepository:
    def __init__(
            self,
            factory: sessionmaker[Session],  # 这是一个工厂，每次调用它，都会生产一个全新的、干净的 Session
            before_event_insert: Callable[[], None] | None = None,
    ) -> None:
        self._factory = factory
        self._before_event_insert = before_event_insert

    def create(self, task: InspectionTask) -> None:
        try:
            # 1. 使用工厂生产一个带自动提交/回滚功能的 session
            with self._factory.begin() as session:
                # 2. 把领域对象翻译成 Row，并加入 session
                session.add( to_task_row (task))

        # 3. 捕获数据库的“主键冲突”异常，翻译成业务异常
        except IntegrityError as exc:
           raise DuplicateTask (str(task.task_id)) from exc


        # 4. 捕获其他所有数据库异常，翻译成通用错误
        except SQLAlchemyError as exc:
           raise RuntimeError("repository database operation failed") from exc


    def get(self,task_id:UUID) -> InspectionTask:
        try:
            with self._factory() as session:
                # 1. 使用 select 查询，并用 scalar() 获取单条记录
               row= session.scalar(
                     select(TaskRow).where(TaskRow.task_id == str(task_id))
                )

               if row is None:
                        raise TaskNotFound(str(task_id))
               return to_domain(row)

        except SQLAlchemyError as exc:
            raise RuntimeError("repository database operation failed") from exc



    def save_transition(self, task: InspectionTask,event:TaskEvent) -> None:
        try:
            with self._factory.begin() as session:
                row = session.scalar(select(TaskRow).where(TaskRow.task_id == str(task.task_id)).with_for_update())
                if row is None:
                    raise TaskNotFound(str(task.task_id))

                if (
                    event.task_id != task.task_id
                    or
                    row.status != event.from_status.value
                    or
                    task.status != event.to_status
                ):
                    raise TaskConflict(f"stale or inconsistent transition: {task.task_id}")

                row.status = task.status.value
                session.flush()

                if self._before_event_insert is not None:
                    self._before_event_insert()

                # 6. 追加新事件
                session.add(to_event_row(event))

        except IntegrityError as exc:
            raise TaskConflict(f"transition conflict: {task.task_id}") from exc
        except SQLAlchemyError as exc:
            raise RuntimeError("repository database operation failed") from exc




    def list_events(self,task_id:UUID) -> tuple[TaskEvent, ...]:
        try:
            with self._factory() as session:

                task_exists = session.get(TaskRow, str(task_id))
                if task_exists is None:
                    raise TaskNotFound(str(task_id))

                rows = session.scalars(
                    select(TaskEventRow)
                    .where(TaskEventRow.task_id == str(task_id))
                    .order_by(TaskEventRow.occurred_at,TaskEventRow.event_id)).all()

                return tuple(to_event_domain(row)for row in rows)

        except SQLAlchemyError as exc:
            raise RuntimeError("repository database operation failed") from exc



