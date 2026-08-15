import asyncio
import hashlib
import json
from datetime import datetime, timezone
from dataclasses import dataclass, replace
from enum import Enum
from typing import Callable, Mapping
from uuid import UUID



class DuplicateTask(RuntimeError):
    pass


class IdempotencyConflict(RuntimeError):
    pass

class TaskNotFound(RuntimeError):
    pass

class TaskConflict(Exception):
    pass

class Status(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


ALLOWED = {Status.PENDING: frozenset({Status.RUNNING, Status.CANCELLED}),
           Status.RUNNING: frozenset({Status.COMPLETED, Status.FAILED, Status.CANCELLED}),
           Status.COMPLETED: frozenset(),
           Status.FAILED: frozenset(),
           Status.CANCELLED: frozenset(),
           }

def ensure_aware_datetime(value:object, field_name:str)->datetime:
    if not isinstance(value,datetime):
        raise ValueError(f"{field_name} is not datetime")
    if value.tzinfo is None:
        raise ValueError(f"{field_name} is not timezone-aware")
    if value.utcoffset() is None:
        raise ValueError(f"{field_name} is not timezone-aware")
    return value



@dataclass(frozen=True)
class Task:
    task_id: UUID
    workstation_id: str
    created_at: datetime
    deadline:  datetime
    status: Status= Status.PENDING

    def __post_init__(self) -> None:
        clean = self.workstation_id.strip()
        if not clean:
            raise ValueError("Workstation ID must not be empty")
        object.__setattr__(self, "workstation_id", clean)
        ensure_aware_datetime(self.created_at, "created_at")
        ensure_aware_datetime(self.deadline, "deadline")
        if self.created_at >= self.deadline:
            raise ValueError("deadline must be after created_at")

    def transition(self, target: Status, occurred_at: datetime):
        ensure_aware_datetime(occurred_at, "occurred_at")
        if target not in ALLOWED.get(self.status, frozenset()):
            raise TaskConflict(
                f"illegal transition: {self.status.value} -> {target.value}"
            )
        updated = replace(self, status=target)
        return updated, Event(self.task_id, self.status, target)

def task_to_dict(task: Task) -> dict[str, object]:
    return {
        "workstation_id": str(task.workstation_id),
        "deadline": task.deadline.astimezone(timezone.utc).isoformat(),
        "created_at": task.created_at.astimezone(timezone.utc).isoformat(),
        "task_id": str(task.task_id),
        "status": task.status.value
    }

def fingerprint(payload: object) -> str:
    try:
        text = json.dumps(
            payload,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
    except (TypeError, ValueError) as exc:
        raise ValueError("payload must be finite JSON") from exc

    return hashlib.sha256(text.encode("utf-8")).hexdigest().strip()




@dataclass(frozen=True)
class Event:
    task_id: UUID
    before: Status
    after: Status

@dataclass(frozen=True)
class IdempotencyRecord:
    """幂等账本一行（单元 3）：键 / 指纹 / 任务 / 响应 四要素。"""
    #  五个字段：key / fingerprint / task_id / status_code / response_json
    #          注意：response_json 存 str 不存 dict（单元 8 防篡改，测试 9）
    key:str
    workstation_id: str
    fingerprint:str
    task_id: UUID
    # status_code: int
    # response_json:str

    # def response_body(self) -> dict[str, object]:
    #     result = json.loads(self.response_json)
    #     if not isinstance(result, dict):
    #         raise RuntimeError("response must be a JSON object")
    #     return result



@dataclass(frozen=True)
class CreateOutcome:
    """每次 create_once 的结果信封（单元 3）。"""
    # 三件套：created / task / record
    created:bool
    task: Task
    record:IdempotencyRecord



def _parse_aware_datetime(raw: object, field_name: str) -> datetime:
    """把请求里的 ISO-8601 字符串解析成带时区的 datetime。

    三个实测铁证之一（速查卡第 3 条）：
    `datetime.fromisoformat()` 接受 naive datetime（无时区），
    所以解析之后必须检查 `utcoffset()`——否则会放行"裸时间"。
    """
    if not isinstance(raw, str):
        raise ValueError(f"{field_name} must be an ISO-8601 string")
    try:
        value = datetime.fromisoformat(raw.replace("Z","+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field_name} must be valid ISO-8601") from exc

    if value.utcoffset() is  None or value.tzinfo is None:
        raise ValueError(f"{field_name} must be timezone-aware")
    return value



class Repository:
    def __init__(self, before_commit: Callable[[], None] = lambda: None) -> None:
        #  初始化存储任务的字典 (键为 UUID，值为 InspectionTask)
        self._items: dict[UUID, Task] = {}

        # 初始化存储事件的字典 (键为 UUID，值为 TaskEvent 的列表)
        self._events: dict[UUID, list[Event]] = {}
        self._records: dict[str, IdempotencyRecord] = {}
        self._before_commit = before_commit




    def create(self, task: Task) -> None:
        if task.task_id  in self._items:
            raise TaskConflict(f"Task {task.task_id} already exists")
        self._items[task.task_id] = task
        self._events[task.task_id] = []

    def get(self, task_id: UUID) -> Task:
        try:
         return self._items[task_id]
        except KeyError as e:
            raise TaskNotFound(str(task_id)) from e

    def save_transition(self,  task: Task,event:Event) -> None:
        current = self.get(task.task_id)
        if (
            current.status != event.before
            or task.status != event.after
            or task.task_id != event.task_id
        ):
            raise TaskConflict(f"Task {event.task_id} not found")
        self._items[task.task_id] = task
        self._events[task.task_id].append(event)


    def list_events(self, task_id: UUID) -> tuple[Event, ...]:
        self.get(task_id)
        event=self._events[task_id]
        return tuple(event)

    def create_once(self, key:str, fingerprint:str, task:Task) ->  tuple[Task, bool]:
        strip = key.strip()
        if not strip:
            raise ValueError("idempotency key must not be blank")
        if (
                len(fingerprint) != 64
                or any(character not in "0123456789abcdef" for character in fingerprint)
        ):
            raise ValueError("fingerprint must be a SHA-256 hex digest")

        existing = self._records.get(strip)
        if existing:
            if existing.fingerprint != fingerprint:
                raise IdempotencyConflict("idempotency key reused with different request")
            if existing.workstation_id != task.workstation_id:
                raise IdempotencyConflict("idempotency key reused with different request")
            if existing.fingerprint == fingerprint:
                return self.get(existing.task_id), False
        else:
            items = dict(self._items)
            events = {key: list(value) for key, value in self._events.items()}
            records = dict(self._records)
            items[task.task_id] = task
            events[task.task_id] = []
            records[strip] = IdempotencyRecord(
                key=strip,
                fingerprint=fingerprint,
                task_id=task.task_id,
                workstation_id=task.workstation_id,
            )
            self._before_commit()
            self._items = items
            self._events = events
            self._records = records

            return task, True

class Application:
    def __init__(
        self,
        repository: Repository,
        clock: Callable[[], datetime],
    ) -> None:
        self._repository = repository
        self._clock = clock

    def submit(
            self,
            idempotency_key: str,
            payload: Mapping[str, object],
    ) -> tuple[Task, bool]:
        required = {"task_id", "workstation_id", "deadline"}
        missing = sorted(required.difference(payload))
        if missing:
            raise ValueError(f"missing fields: {', '.join(missing)}")
        created_at = self._clock()
        try:
            task_id = UUID(str(payload["task_id"]))

            deadline = _parse_aware_datetime(payload["deadline"], "deadline")
        except ValueError as exc:
            raise ValueError("invalid task_id or deadline") from exc
        task = Task(
            task_id=task_id,
            workstation_id=str(payload["workstation_id"]),
            created_at=created_at,
            deadline=deadline,
            status=Status.PENDING,
        )
        return self._repository.create_once(
            idempotency_key,
            fingerprint(payload),
            task,
        )

    def get(self, task_id: UUID) -> Task:
        return self._repository.get(task_id)

    def cancel(self, task_id: UUID) -> Task:
        current = self.get(task_id)
        updated, event = current.transition(Status.CANCELLED, self._clock())
        self._repository.save_transition(updated, event)
        return updated

    async def run(self, task_id: UUID, operation, *, timeout_s: float) -> Task:
        current = self.get(task_id)
        running, event = current.transition(Status.RUNNING, self._clock())
        self._repository.save_transition(running, event)
        try:
            async with asyncio.timeout(timeout_s):
                await operation()
        except TimeoutError:
            failed, failure_event = running.transition(
                Status.FAILED,
                self._clock(),
            )
            self._repository.save_transition(failed, failure_event)
            return failed
        completed, completion_event = running.transition(
            Status.COMPLETED,
            self._clock(),
        )
        self._repository.save_transition(completed, completion_event)
        return completed


class TaskHttpAdapter:
    def __init__(
        self,
        application: Application,
        clock: Callable[[], datetime],
    ) -> None:
        self._application = application
        self._clock = clock

    def handle(
            self,
            method: str,
            path: str,
            body: Mapping[str, object] | None = None,
            idempotency_key: str = "",
    ) -> tuple[int, dict[str, object]]:
        try:
            if method == "POST" and path =="/tasks":
                task,create = self._application.submit(idempotency_key, body or {})
                return (
                   201 if create else 200,
                   {"task": task_to_dict(task), "replayed": not create}
                )

            if method == "GET" and path.startswith("/tasks/"):
                task_id = UUID(path.split("/")[-1])
                return 200, {"task": task_to_dict(self._application.get(task_id))}
            return 404, {"error": {"code": "ROUTE_NOT_FOUND"}}
        except ValueError:
            return 422, {"error": {"code": "INVALID_INPUT"}}
        except TaskNotFound:
            return 404, {"error": {"code": "TASK_NOT_FOUND"}}
        except TaskConflict:
            return 409, {"error": {"code": "CONFLICT"}}








