# src/industrial_task_service/domain.py
import json
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from enum import Enum
from typing import Mapping, TypeVar
from uuid import UUID, uuid4

T = TypeVar("T")

class Priority(str, Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"

class TaskStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

@dataclass(frozen=True)
class TaskEvent:
    task_id: UUID
    from_status: TaskStatus
    to_status: TaskStatus
    occurred_at: datetime
    event_id: UUID = field(default_factory=uuid4)


ALLOWED = {TaskStatus.PENDING: frozenset({TaskStatus.APPROVED, TaskStatus.CANCELLED}),
           TaskStatus.APPROVED: frozenset({TaskStatus.RUNNING, TaskStatus.CANCELLED}),
           TaskStatus.RUNNING: frozenset({TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED}),
           TaskStatus.COMPLETED: frozenset(),
           TaskStatus.FAILED: frozenset(),
           TaskStatus.CANCELLED: frozenset(),
           }



@dataclass(frozen=True)
class InspectionTask:
    workstation_id: str
    deadline: datetime
    created_at: datetime
    priority: Priority = Priority.NORMAL
    retry_limit: int = 0
    task_id: UUID = field(default_factory=uuid4)
    status: TaskStatus = TaskStatus.PENDING

    def __post_init__(self)->None:

        required_workstation_id(self.workstation_id)
        required_retry(self.retry_limit)
        ensure_aware_datetime(self.created_at,"created_at")
        ensure_aware_datetime(self.deadline,"deadline")
        if self.created_at>=self.deadline:
            raise ValueError("deadline must be after created_at")




    def transition_to(
        self,
        target: TaskStatus,
        occurred_at: datetime,
    ) -> tuple["InspectionTask", TaskEvent]:
         if target not in  ALLOWED.get(self.status,frozenset()):
             raise ValueError(f"illegal transition: {self.status.value} -> {target.value}")
         ensure_aware_datetime(occurred_at, "occurred_at")
         if  occurred_at < self.created_at:
           raise ValueError("illegal transition")
         # 规则 6：合法转换返回新任务和事件，不修改原任务
         updated = replace(self, status=target)

         return updated, TaskEvent(self.task_id,self.status,target,occurred_at)

def exercise_not_implemented() -> T:
    raise NotImplementedError("complete the D02 independent implementation")

REQUIRED = {"task_id", "workstation_id", "priority","retry_limit","deadline"}

def parse_inspection_task(
    payload: Mapping[str, object],
    created_at: datetime,
) -> InspectionTask:
    fields = missing_fields(payload)
    if  fields:
        raise ValueError("missing fields")


    task_id = required_task_id(payload.get('task_id'))
    workstation_id = required_workstation_id(payload.get('workstation_id'))
    priority = required_priority(payload.get('priority'))
    retry = required_retry(payload.get('retry_limit'))
    deadline = required_deadline(payload.get('deadline'),created_at)
    return InspectionTask(
        task_id=task_id,
        created_at=created_at,
        priority=priority,
        retry_limit=retry,
        workstation_id=workstation_id,
        deadline=deadline,
    )

def ensure_aware_datetime(value:object, field_name:str)->datetime:
    if not isinstance(value,datetime):
        raise ValueError(f"{field_name} is not datetime")
    if value.tzinfo is None:
        raise ValueError(f"{field_name} is not timezone-aware")
    if value.utcoffset() is None:
        raise ValueError(f"{field_name} is not timezone-aware")
    return value

def required_deadline(raw:object,created_at: datetime)->datetime:
    if not isinstance(raw, str):
        raise ValueError(f"deadline  must be ISO-8601 text")
    try:
     fromisoformat = datetime.fromisoformat(raw)
    except (ValueError, TypeError) as exc:
        raise ValueError(f"deadline  must be ISO-8601 text") from exc
    if fromisoformat.tzinfo is None or fromisoformat.utcoffset() is None:
        raise ValueError(f"deadline  must be  timezone-aware")
    astimezone = fromisoformat.astimezone(timezone.utc)

    if created_at.tzinfo is None or created_at.utcoffset() is None:
        raise ValueError(f"created_at must be  timezone-aware")

    if astimezone <= created_at:
        raise ValueError("deadline must be after created_at")
    return  astimezone

def required_priority(raw:object)->Priority:
    if not isinstance(raw,str):
        raise ValueError('Priority must be a string')
    try:
     return Priority(raw.strip().lower())
    except ValueError as e:
        raise ValueError('priority must be low, normal,  high,or critical') from e

def required_workstation_id(workstation_id:str)->str:
    if not isinstance(workstation_id, str):
        raise ValueError("workstation_id must be str ")
    cleaned = workstation_id.strip()
    if not cleaned:
        raise ValueError("workstation_id must not be blank")

    return cleaned

def required_task_id(task_id: object) -> UUID:
    if not isinstance(task_id, str):
        raise ValueError("task_id must be str ")
    try:
        return UUID(task_id)
    except ValueError as e:
        raise ValueError(f"task_id must be a UUID string") from e


def required_retry(value: object) -> int:
    if type(value) is not int or not 0 <= value <= 3:
        raise ValueError("retry_limit must be 0..3")
    return value


def missing_fields(
    payload: Mapping[str, object]
)->list[str]:
    return sorted(REQUIRED.difference(payload))

def task_to_dict(task: InspectionTask) -> dict[str, object]:
    return {
    "workstation_id": str(task.workstation_id),
    "deadline": task.deadline.astimezone(timezone.utc).isoformat(),
    "created_at": task.created_at.astimezone(timezone.utc).isoformat(),
    "priority": task.priority.value,
    "retry_limit": task.retry_limit,
    "task_id": str(task.task_id),
    "status": task.status.value
    }

def event_to_dict(event: TaskEvent) -> dict[str, str]:
    return  {
    "task_id": str(event.task_id),
    "from_status": str(event.from_status.value),
    "to_status": str(event.to_status.value),
    "occurred_at": event.occurred_at.astimezone(timezone.utc).isoformat(),
    "event_id": str(event.event_id)
    }
