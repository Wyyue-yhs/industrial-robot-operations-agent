from collections.abc import Callable
from uuid import UUID

from industrial_task_service.domain import InspectionTask, TaskEvent
from industrial_task_service.errors import DuplicateTask, TaskNotFound, TaskConflict


# 假设以下导入在你的项目中已存在
# from ..domain import InspectionTask, TaskEvent
# from ..errors import DuplicateTask, TaskConflict, TaskNotFound


class InMemoryTransactionalTaskRepository:
    def __init__(
            self,
            before_event_commit: Callable[[], None] | None = None,
    ) -> None:
        #  初始化存储任务的字典 (键为 UUID，值为 InspectionTask)
        self._items: dict[UUID, InspectionTask] = {}

        # 初始化存储事件的字典 (键为 UUID，值为 TaskEvent 的列表)
        self._events: dict[UUID, list[TaskEvent]] = {}

        # 保存故障注入函数
        self._before_event_commit = before_event_commit

    def create(self, task: InspectionTask) -> None:
        # 【规则 1】检查任务是否已存在。如果存在，抛出 DuplicateTask。
        # 提示：注意异常信息可以传入 task_id 的字符串形式。
        # 第一步：找茬（检查是否已存在）
        if task.task_id in self._items:
            # 【情况 A】：如果存在（True） -> 触发拦截，直接抛出异常，函数结束！
            raise DuplicateTask(str(task.task_id))

        # 【情况 B】：如果不存在（False） -> 跳过上面的 if，来到下面这里
        # 【规则 1】如果不存在，保存任务，并为其初始化一个空的事件列表。
        ...
        self._items[task.task_id] = task
        self._events[task.task_id]=[]

    def get(self, task_id: UUID) -> InspectionTask:
        # 【规则 5】尝试获取任务。
        # 提示：使用 try...except KeyError 捕获缺失，并抛出 TaskNotFound。
        # 注意：一定要使用 `from exc` 保留异常链！
        try:
         return self._items[task_id]
        except KeyError as e:
            raise TaskNotFound(str(task_id)) from e



    def save_transition(
            self,
            task: InspectionTask,
            event: TaskEvent,
    ) -> None:
        # 【规则 2 & 5】获取当前存量任务 (current)。如果不存在，抛出 TaskNotFound (记得 from exc)。
        ...
        current = self.get(task.task_id)
        # 【规则 3】校验状态一致性：
        # 1. event.task_id 必须等于 task.task_id
        # 2. current.status 必须等于 event.from_status
        # 3. task.status 必须等于 event.to_status
        # 如果不满足，抛出 TaskConflict。
        if (
                event.task_id != task.task_id
            or
                current.status !=event.from_status
            or task.status !=event.to_status
        ):
            raise TaskConflict(f"stale or inconsistent transition: {task.task_id}")


        # ==========================================
        # 【规则 4】核心难点：实现内存事务（保证原子性）
        # ==========================================

        # 步骤 A: 创建“暂存区”。
        # 注意：_items 是字典，_events 也是字典，但 _events 的值是列表！
        # 提示：你需要对 _items 进行拷贝，同时需要对 _events 进行“深一点的拷贝”
        # (确保修改暂存区的列表时，不会影响到原字典里的列表)。
        staged_items = dict(self._items)

        staged_events = {task_id:list(events) for task_id, events in self._events.items()}


        # 步骤 B: 在暂存区中应用变更。
        # 将新的 task 放入 staged_items，将新的 event 追加到 staged_events 对应的列表中。
        staged_items[task.task_id] = task

        # breakpoint()
        # 步骤 C: 触发可选的故障注入回调 (模拟事件阶段故障)。
        if self._before_event_commit is not None:
            self._before_event_commit()
        staged_events[task.task_id].append(event)
        # 步骤 D: “提交”事务。
        # 只有走到这里没有报错，才能把暂存区替换为正式状态。
        self._items =staged_items
        self._events = staged_events

    def list_events(self, task_id: UUID) -> tuple[TaskEvent, ...]:
        # 【规则 5】获取事件列表。如果任务不存在，抛出 TaskNotFound (记得 from exc)。
        # 提示：接口契约要求返回 tuple，记得将 list 转换为 tuple。
        self.get(task_id)
        event = self._events[task_id]
        return tuple(event)

    def counts(self) -> tuple[int, int]:
        # 辅助方法：计算并返回 (任务总数, 事件总数)
      return (len(self._items), sum(len(events) for events in self._events.values()))