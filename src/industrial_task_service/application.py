# src/industrial_task_service/application.py
import asyncio
from collections.abc import Awaitable, Callable
from datetime import datetime, timezone
import logging
from typing import final
from uuid import UUID, uuid4

from . import domain
from .domain import (
    InspectionTask,
    Priority,
    TaskEvent,
    TaskStatus,
    parse_inspection_task,
)
from .errors import RepositoryFailure, TaskError
from .executor import (
    ExecutionResult,
    PermanentExecutionError,
    execute_with_retry,
)
from .repository import TaskRepository
from .service import TaskService as RepositoryTaskService


class TaskService(RepositoryTaskService):
    """D06 application operations built on the frozen D03 service.

    值班长：只编排，不立法。状态机规则在 domain，落库在 repository，
    重试策略在 executor——这里只负责"按流程把它们串起来"。
    """

    def create_task(
        self,
        workstation_id: str,
        deadline: datetime,
        created_at: datetime,
        retry_limit: int,
        task_id: UUID | None = None,
        priority: Priority = Priority.NORMAL,
    ) -> InspectionTask:
        """创建并落库一个 pending 任务，返回领域对象。"""
        #  实现要点（提示，非答案）：
        #   1) task_id 为 None 时用 uuid4() 生成
        #   2) 把参数组装成一个 dict —— 键名以 parse_inspection_task 期待什么为准，
        #      去读你写的 domain.parse_inspection_task 的契约（它是唯一权威）
        #   3) deadline 是 datetime，JSON 里只能用字符串 —— 序列化格式用什么？
        #      （提示：去查 datetime 的标准 ISO 序列化方法，你 repository 层也用它）
        #   4) parse_inspection_task(payload, created_at) 得到领域对象
        #   5) 用基类（D03 service）的 register 落库 —— 它会自动产生创建事件
        if task_id is None:
            task_id = uuid4()
        payload={
            "workstation_id": workstation_id,
            "deadline": deadline.isoformat(),
            "retry_limit": retry_limit,
            "task_id": str(task_id),
            "priority": priority.value,
        }
        task = parse_inspection_task(payload,created_at)

        self.register(task)

        return task


    def cancel_task(
        self,
        task_id: UUID,
        occurred_at: datetime,
    ) -> tuple[InspectionTask, TaskEvent]:
        """把任务迁移到 CANCELLED，返回 (新任务, 事件)。"""
        #  实现要点：
        #   1) 基类 D03 service 有现成方法做"加载 + 查状态机 + 落库 + 返回 (新任务, 事件)"
        #   2) 你只需传"目标状态"——哪一个是取消？(TaskStatus 枚举里挑)
        #   3) 注意：非法前态（比如已完成的任务再取消）会由 domain 抛 Conflict，这里不拦不吞


        return  self.transition(task_id, TaskStatus.CANCELLED,occurred_at)


    def list_events(self, task_id: UUID) -> tuple[TaskEvent, ...]:
        """返回任务的全部事件（时间顺序）。"""
        #  实现要点：
        #   1) 直接委托 self._repository.list_events —— 但要做异常翻译
        #   2) 翻译规则：TaskError 保持原样上抛；其他异常（IO/JSON 损坏）
        #      包成 RepositoryFailure（还记得 from exc 保留根因吗）
        try:
            return self._repository.list_events(task_id)
        except TaskError:
            raise
        except Exception as e:
            raise RepositoryFailure(f"list events failed: {task_id}") from e



    async def execute(
        self,
        task_id: UUID,
        operation: Callable[[], Awaitable[str]],
        *,
        occurred_at: datetime,
        correlation_id: str,
        logger: logging.Logger,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ) -> tuple[InspectionTask, ExecutionResult]:
        """完整执行一个任务，返回 (终态任务, 执行结果)。

        编排旅程见上图：approved → running → 执行 → completed/failed。
        三条退出路径：正常返回；永久错误 re-raise；取消 re-raise。
        """
        #  实现要点（提示，非答案）：
        #   1) 先 approved、再 running —— 每一步都调基类 transition，
        #      它会自动落一个事件，所以审计轨迹是免费的（别手动追加事件！）
        #   2) retry_limit 从哪来？running 任务自己的字段（它带着创建时的限额）
        #   3) execute_with_retry 的调用参数看 D05 签名；timeout_s 固定 1.0 即可
        #   4) sleep 参数必须透传下去 —— 为什么？（测试要注入 Fake sleep）
        #   5) 正常分支：result.status == "completed" 决定终态是 COMPLETED 还是 FAILED
        #   6) 永久错误：先把任务迁到 FAILED，再 re-raise（不能吞）
        #   7) asyncio.CancelledError：先把任务迁到 CANCELLED，再 re-raise
        #      注意：CancelledError 在 3.8+ 继承 BaseException，普通 except 抓不到

        approved_task, _ = self.transition(task_id, TaskStatus.APPROVED, occurred_at)
        running_task, _ = self.transition(approved_task.task_id, TaskStatus.RUNNING, occurred_at)

        try:
            result = await execute_with_retry(
                operation, task_id=str(running_task.task_id),
                correlation_id=correlation_id, timeout_s=1.0,
                retry_limit=running_task.retry_limit,
                logger=logger, sleep=sleep,
            )
        except PermanentExecutionError:
        #  ① 迁移到 FAILED（transition 返回值用 _ 丢掉）
        #  ② re-raise（不能吞）
              self.transition(running_task.task_id, TaskStatus.FAILED, occurred_at)
              raise     # 裸 raise = 原样重抛当前异常，保留 traceback
        except asyncio.CancelledError:
        #  ① 迁移到 CANCELLED
        #  ② re-raise
              self.transition(running_task.task_id, TaskStatus.CANCELLED, occurred_at)
              raise
        # ↓↓↓ 只有 try 成功才会执行到这里（此时 result 一定已赋值）↓↓↓
        if result.status == "completed":
            final_status = TaskStatus.COMPLETED
        else:
            final_status = TaskStatus.FAILED

        final_task, _ = self.transition(running_task.task_id, final_status, occurred_at)
        return final_task, result







