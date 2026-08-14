# src/industrial_task_service/idempotency.py
"""D03：幂等创建层 —— IdempotentTaskRepository 的 create_once（三分支 + Copy-on-write 原子提交）。

填写规则：`[填空 N]` 处是你要想清楚并补上的关键逻辑。
填不出来时，先看 F 盘桥文档（D03_迁移桥文档.md）墩②转置矩阵与墩③决策点，再回头想概念；
实在卡住再问导师（按规矩只讲概念，不填答案）。
"""

import hashlib
import json
from dataclasses import dataclass
from typing import Callable, Mapping, Protocol
from uuid import UUID



from .domain import InspectionTask, TaskEvent
from .errors import DuplicateTask, TaskConflict, TaskNotFound
from .repository import TaskRepository


class IdempotencyConflict(TaskConflict):
    """同 Key 被不同内容复用 → 409（继承 TaskConflict，D01 的 409 映射直接复用）。"""


def canonical_json(payload: Mapping[str, object]) -> str:
    """dict → 稳定字符串：同一内容只有一种写法（单元 2）。"""
    # [填空 1] json.dumps 四个固定参数：sort_keys / separators / ensure_ascii / allow_nan
    #          对 NaN / 不可序列化对象：统一转 ValueError 并保留根因（from exc）
    try:
        return json.dumps(
            payload,
            ensure_ascii=False,
            allow_nan=False,
            separators=(",", ":"),
            sort_keys=True,
        )
    except (TypeError, ValueError) as exc:
        raise ValueError("payload must be finite JSON data") from exc

def request_fingerprint(payload: Mapping[str, object]) -> str:
    """canonical → SHA-256 64 位指纹（单元 2）。"""
    # [填空 2] hashlib.sha256(...).hexdigest()，注意先 encode("utf-8")
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class IdempotencyRecord:
    """幂等账本一行（单元 3）：键 / 指纹 / 任务 / 响应 四要素。"""
    # [填空 3] 五个字段：key / fingerprint / task_id / status_code / response_json
    #          注意：response_json 存 str 不存 dict（单元 8 防篡改，测试 9）
    key:str
    fingerprint:str
    task_id: UUID
    status_code: int
    response_json:str

    def response_body(self) -> dict[str, object]:
        # [填空 4] 每次 json.loads 返回新对象；反序列化结果非 dict 抛 RuntimeError（单元 8，测试 9）
        result = json.loads(self.response_json)
        if not isinstance(result, dict):
            raise RuntimeError("response must be a JSON object")
        return result


@dataclass(frozen=True)
class CreateOutcome:
    """每次 create_once 的结果信封（单元 3）。"""
    # [填空 5] 三件套：created / task / record
    created:bool
    task: InspectionTask
    record:IdempotencyRecord


class IdempotentTaskRepository(TaskRepository, Protocol):
    """扩展契约：W01 四方法保留 + 只新增 create_once（单元 8）。"""

    def create_once(
        self,
        *,
        key: str,
        fingerprint: str,
        task: InspectionTask,
        response_body: Mapping[str, object],
        status_code: int = 201,
    ) -> CreateOutcome:
        raise RuntimeError("Protocol declaration is not an implementation")


class InMemoryIdempotentTaskRepository:
    """实现类：任务表 / 事件表 / 幂等表 三本账 + before_commit 故障点（单元 5）。"""

    def __init__(self, before_commit: Callable[[], None] = lambda: None) -> None:
        # [填空 6] 三个状态容器 + 故障钩子：
        #          _items: dict[UUID, InspectionTask]      （W01 原样）
        #          _events: dict[UUID, list[TaskEvent]]   （W01 原样）
        #          _records: dict[str, IdempotencyRecord] （幂等账本：key → record）
        #          _before_commit = before_commit          （单元 5 故障点，测试 7 注入用）

        self._items: dict[UUID, InspectionTask]={}
        self._events: dict[UUID, list[TaskEvent]]={}
        self._records: dict[str, IdempotencyRecord]={}
        self._before_commit = before_commit



    @property
    def task_count(self) -> int:
        # [填空 7] 任务表规模（单元 6 仪表盘；测试 7 断言 (0, 0) 的第一位数）
        return len(self._items)

    @property
    def record_count(self) -> int:
        # [填空 8] 幂等表规模（单元 6 仪表盘；测试 7 断言 (0, 0) 的第二位数）
        return len(self._records)


    # ------------------------------------------------------------
    # W01 四方法：原样保留（单元 8，测试 10）
    # [填空 9] 从你自己工程的 repository.py → InMemoryTaskRepository 抄这四个方法，
    #          注意：必须使用本类的 self._items / self._events（同一本账，禁止另建 Store）
    # ------------------------------------------------------------

    def create(self, task: InspectionTask) -> None:
       if task.task_id in self._items:
           raise DuplicateTask(task.task_id)
       self._items[task.task_id] = task
       self._events[task.task_id] = []

    def get(self, task_id: UUID) -> InspectionTask:
        try:
            return self._items[task_id]
        except KeyError as e:
            raise TaskNotFound(task_id)from e

    def save_transition(self, task: InspectionTask, event: TaskEvent) -> None:
        try:
            self._items[task.task_id]
        except KeyError as e:
            raise TaskNotFound(task.task_id)from e

        if(task.task_id != event.task_id
        or self.get(task.task_id).status!=event.from_status
        or task.status != event.to_status):
            raise TaskConflict(task.task_id)
        self._items[task.task_id]=task
        self._events[task.task_id].append(event)

    def list_events(self, task_id: UUID) -> tuple[TaskEvent, ...]:
        try:
            event_list = self._events[task_id]
            return tuple(event_list)
        except KeyError as e:
            raise TaskNotFound(task_id)from e

    # ------------------------------------------------------------
    # 唯一新增：create_once —— 幂等引擎总闸（单元 4/5/7）
    # ------------------------------------------------------------

    def create_once(
        self,
        *,
        key: str,
        fingerprint: str,
        task: InspectionTask,
        response_body: Mapping[str, object],
        status_code: int = 201,
    ) -> CreateOutcome:
        # [填空 10] 入口三防（单元 4/7，测试 6）：
        #           ① key.strip() 归一化，strip 后为空 → ValueError("idempotency key must not be blank")
        #           ② len(fingerprint) != 64 → ValueError("fingerprint must be a SHA-256 hex digest")
        strip = key.strip()
        if not strip:
            raise ValueError("idempotency key must not be blank")
        if (
                len(fingerprint) != 64
                or any(character not in "0123456789abcdef" for character in fingerprint)
        ):
            raise ValueError("fingerprint must be a SHA-256 hex digest")


        # [填空 11] 查账本：existing = self._records.get(normalized)（用 .get 不抛 KeyError）
        existing = self._records.get(strip)

        # [填空 12] 有记录分支（单元 4，测试 4/5）：
        #           指纹不同 → raise IdempotencyConflict("idempotency key reused with different request")
        #           指纹相同 → 重放：CreateOutcome(False, self.get(existing.task_id), existing)
        #                     （绝不重新生成 task_id！）

        if existing:
            if existing.fingerprint != fingerprint:
              raise IdempotencyConflict("idempotency key reused with different request")
            if existing.fingerprint == fingerprint:
                return CreateOutcome(
                    created = False,
                    task=self.get(existing.task_id),
                    record = existing
                )
        # [填空 13] 新建前最后一道闸（单元 4/7，测试 8）：
        #           task.task_id 已在 self._items → raise DuplicateTask(...)
        #           （位置在查账本之后、写副本之前）
        if task.task_id in self._items:
            raise DuplicateTask(task.task_id)

        # [填空 14] Copy-on-write 原子提交（单元 5，测试 7）：
        #           ① 复制三集合到局部变量（events 要 {k: list(v)} 深一层）
        #           ② 副本上加 task / 空事件列表 / record（status_code 用参数）
        #           ③ self._before_commit() —— 故障点，必须在替换之前！
        #           ④ 一次性替换 self._items / self._events / self._records
        #           ⑤ 返回 CreateOutcome(True, task, record)
        items = dict(self._items)
        events = {key: list(value) for key, value in self._events.items()}
        records = dict(self._records)
        items[task.task_id] = task
        events[task.task_id] = []
        records[strip] = IdempotencyRecord(
            key=strip,
            fingerprint=fingerprint,
            task_id=task.task_id,
            status_code=status_code,
            response_json=json.dumps(response_body),
        )
        self._before_commit()
        self._items =items
        self._events =events
        self._records =records

        return CreateOutcome(
            created=True,
            task=task,
            record=IdempotencyRecord(
                key=strip,
                fingerprint=fingerprint,
                task_id=task.task_id,
                status_code=status_code,
                response_json=json.dumps(response_body),
            )
        )
