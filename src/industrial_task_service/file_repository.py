# src/industrial_task_service/file_repository.py
from datetime import datetime, timezone
import json
from pathlib import Path
from uuid import UUID

from .domain import InspectionTask, Priority, TaskEvent, TaskStatus
from .errors import DuplicateTask, TaskConflict, TaskNotFound


def ensure_aware_utc(value):
    # 如果时间没有时区信息 (tzinfo is None)
    if value.tzinfo is None:
        # 就强行给它贴上 UTC 时区的标签
        return value.replace(tzinfo=timezone.utc)
    # 如果有时区，就统一转换成 UTC 标准时间
    return value.astimezone(timezone.utc)


class JsonStateRepository:
    """Local D03 TaskRepository implementation for repeatable CLI evidence.

    两条核心纪律（知识单元 3 + 4）：
    - 每次操作先重读文件（文件是唯一共享状态，进程间不共享内存）
    - 写回用原子写（同目录 .tmp + replace），失败保留旧文件
    """

    def __init__(self, path: Path) -> None:
        #  只存路径，不读文件（路径注入，测试才能换临时目录）
        self.path = path

    def _read(self) -> dict[str, object]:
        #  文件不存在 → 返回默认空结构 {"tasks": {}, "events": {}}
        #  json.loads 解析失败 → 让它冒上去（损坏必须显式报错，不静默）
        #  根必须是 dict，否则显式抛错
        #  自己决定：tasks/events 字段缺失 → 补默认空（宽容）还是报错（严格）？
        # 文件不存在 = 新仓库第一次启动	"缺失"这一种边界
        if not self.path.exists():
            # 返回默认空状态，而不是报错	缺失 = 从头开始，合理兜底
            return {"tasks": {}, "events": {}}
        value = json.loads(self.path.read_text(encoding="utf-8"))
        if not isinstance(value, dict):
            raise json.JSONDecodeError("state root must be an object", "", 0)
        tasks = value.get("tasks")
        events = value.get("events")
        # 校验解析结果根必须是对象（JSON 的 {...}）	防御：文件存在但内容不是对象
        if not isinstance(tasks, dict) or not isinstance(events, dict):
            # 根类型不对 → 显式报错	损坏绝不静默吞掉
            raise ValueError("state tasks and events must be objects")
        return value

    def _write(self, state: dict[str, object]) -> None:
# mkdir(parents=True, exist_ok=True) 保证目录存在
# 同目录临时文件（with_suffix(".tmp")）→ 写 → replace（原子替换）
# 序列化选项（ensure_ascii/indent/sort_keys）随你，但输出要可读、往返一致
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(self.path.suffix + ".tmp")
        temporary.write_text(json.dumps(state,ensure_ascii=False, sort_keys=True),encoding="utf-8")
        temporary.replace(self.path)




    @staticmethod
    def _encode_task(task: InspectionTask) -> dict[str, object]:
        # : UUID → str；datetime → isoformat；Enum → .value；int 保持 int
        #       这些字符串必须能被 _decode_task 原样还原（往返一致）
        return dict(
            task_id=str(task.task_id),  # 把 UUID 变成字符串
            workstation_id=task.workstation_id,
            priority=task.priority.value,  # 把枚举变成字符串
            retry_limit=task.retry_limit,
            status=task.status.value,  # 把枚举变成字符串
            created_at=ensure_aware_utc(task.created_at).isoformat(),
            # encode 也先转 UTC 再存：
            deadline=ensure_aware_utc(task.deadline).isoformat(),

        )

    @staticmethod
    def _decode_task(data: dict[str, object]) -> InspectionTask:
        # : 逆变换：str → UUID / fromisoformat / Priority(value) / TaskStatus(value)
        #       字段缺失或类型不对时抛什么？（TaskError 体系里挑）
        return InspectionTask(
            workstation_id=str(data["workstation_id"]),
            deadline=ensure_aware_utc(datetime.fromisoformat(str(data["deadline"]))),
            created_at=ensure_aware_utc(datetime.fromisoformat(str(data["created_at"]))),
            priority=Priority(data["priority"]),
            status=TaskStatus(data["status"]),
            retry_limit=int(data["retry_limit"]),
            task_id=UUID(str(data["task_id"])),
        )

    @staticmethod
    def _encode_event(event: TaskEvent) -> dict[str, str]:
        # : 编码规则同上
        #   ⚠️ 最关键：你的 TaskEvent.from_status 是 TaskStatus | None 吗？
        #      若是（创建事件为 None），直接 .value 会 AttributeError —— 想好怎么处理
        return dict(
            event_id=str(event.event_id),
            task_id=str(event.task_id),
            from_status=event.from_status.value,
            to_status=event.to_status.value,
            occurred_at=ensure_aware_utc(event.occurred_at).isoformat(),
        )

    @staticmethod
    def _decode_event(data: dict[str, object]) -> TaskEvent:
        # : 逆变换；from_status 为 null 时怎么还原成 None？
        return TaskEvent(
            event_id=UUID(str(data["event_id"])),
            task_id=UUID(str(data["task_id"])),
            from_status=TaskStatus(str(data["from_status"])),
            to_status=TaskStatus(str(data["to_status"])),
            occurred_at=datetime.fromisoformat(str(data["occurred_at"])),
        )

    def create(self, task: InspectionTask) -> None:
        # create：读状态 → 查重 → 写任务 → 初始化空事件列表 → 原子写回
        # : _read → 查重（抛 DuplicateTask）→ 写任务 + 初始化空事件桶 → _write
        #   ⚠️ 想清楚：创建事件落不落库？必须和你 service.register 的实现一致
        state = self._read()
        task_read = state["tasks"]
        event_read =state["events"]
        key = str(task.task_id)
        if  key in task_read:
            raise DuplicateTask(task.task_id)
        task_read[key] = self._encode_task(task)
        event_read[key] = []
        self._write(state)

    def get(self, task_id: UUID) -> InspectionTask:
        #读状态 → 用字符串 ID 取任务 → 反序列化
        # : _read → 取任务 → 不存在抛 TaskNotFound → _decode_task 返回
        #   KeyError 要翻译成 TaskNotFound（from exc 保留根因）
        state = self._read()
        task_read = state["tasks"]
        key = str(task_id)
        try:
            raw = task_read[key]
        except KeyError as exc:
            raise TaskNotFound(str(task_id)) from exc

        return self._decode_task(raw)


    def save_transition(self, task: InspectionTask, event: TaskEvent) -> None:
        # 读状态 → 校验当前状态 → 更新任务 → 追加事件 → 原子写回
        # : _read → 任务不存在抛 TaskNotFound → **stale 校验**：
        #       文件里当前状态 == event.from_status 且 新任务状态 == event.to_status
        #       （防止两个进程基于同一旧状态互相覆盖——乐观并发）
        #       → 更新任务 → 追加事件 → _write
        state = self._read()
        tasks = state["tasks"]
        events = state["events"]
        task_id = str(task.task_id)
        if task_id not in tasks:
            raise TaskNotFound(task_id)
        # 第 2 步：把文件里"当前的任务"解码出来 —— 这是 stale 校验的数据源
        current = self._decode_task(tasks[task_id])

        # 第 3 步：stale 校验（不满足就抛 TaskConflict）
        #   条件 A：文件里的当前状态 == event.from_status 吗？
        #   条件 B：传入的新任务状态 == event.to_status 吗？
        #   两个条件都满足才算"这个转换基于的是最新状态"
        if (current.status !=event.from_status
            or task.status !=event.to_status):
            raise TaskConflict(f"transition conflict: {task.task_id}")


        # 第 4 步：更新任务（存 encode 的 dict，不是领域对象）
        tasks[task_id] = self._encode_task(task)

        # 第 5 步：追加事件（append 进桶，不是覆盖）
        events[task_id].append(self._encode_event(event))

        # 第 6 步：写回整个 state
        self._write(state)




    def list_events(self, task_id: UUID) -> tuple[TaskEvent, ...]:
        # 读状态 → 确认任务存在 → 按顺序反序列化事件
        # : _read → 事件桶（不存在抛 TaskNotFound）→ 逐个解码 → 按顺序返回 tuple
        state = self._read()
        tasks = state["tasks"]
        events_ = state["events"]
        key = str(task_id)
        if key not in tasks:
            raise TaskNotFound(key)
        event = events_[key]
        decoded: list[TaskEvent] = []
        for item in event:
            if not isinstance(item, dict):
                raise json.JSONDecodeError("event must be an object", "", 0)
            decoded.append(self._decode_event(item))
        return tuple(decoded)
