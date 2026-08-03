from datetime import timezone
from uuid import UUID

from industrial_task_service.domain import InspectionTask, Priority, TaskStatus, TaskEvent
from industrial_task_service.persistence.models import TaskRow, TaskEventRow


def ensure_aware_utc(value):
    # 如果时间没有时区信息 (tzinfo is None)
    if value.tzinfo is None:
        # 就强行给它贴上 UTC 时区的标签
        return value.replace(tzinfo=timezone.utc)
    # 如果有时区，就统一转换成 UTC 标准时间
    return value.astimezone(timezone.utc)


def to_task_row(task: InspectionTask) -> TaskRow:
    return TaskRow(
        task_id= str(task.task_id) ,  # 把 UUID 变成字符串
        workstation_id=task.workstation_id,
        priority= task.priority.value , # 把枚举变成字符串
        retry_limit=task.retry_limit,
        status= task.status.value ,   # 把枚举变成字符串
        created_at=ensure_aware_utc(task.created_at),
        deadline=ensure_aware_utc(task.deadline),
    )


def to_domain(row: TaskRow) -> InspectionTask:
    return InspectionTask(
        workstation_id=row.workstation_id,
        deadline=ensure_aware_utc(row.deadline),
        created_at=ensure_aware_utc(row.created_at),
        priority=Priority(row.priority),
        status=TaskStatus(row.status),
        retry_limit=row.retry_limit,
        task_id= UUID (row.task_id),
    )

def to_event_row(event: TaskEvent) -> TaskEventRow:
    return TaskEventRow(
      event_id=str(event.event_id),
      task_id=str(event.task_id),
      from_status=event.from_status.value,
      to_status=event.to_status.value,
      occurred_at=ensure_aware_utc(event.occurred_at),
    )

def to_event_domain(row: TaskEventRow) -> TaskEvent:
    return TaskEvent(
        event_id=UUID(row.event_id),
        task_id=UUID(row.task_id),
        from_status=TaskStatus(row.from_status),
        to_status=TaskStatus(row.to_status),
        occurred_at=ensure_aware_utc(row.occurred_at),

    )
