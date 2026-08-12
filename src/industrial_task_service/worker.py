# src/industrial_task_service/worker.py
"""D02：AsyncTaskWorker —— 单消费者、有界队列、FIFO、两种取消、优雅关闭。

填写规则：`[填空 N]` 处是你要想清楚并补上的关键逻辑。
填不出来时，先看本文件顶部「积木对照表」，再回头想概念；实在卡住再问。
"""

import asyncio
import logging
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol
from uuid import UUID




# ============================================================
# 冻结接口（第 5 节题面，不得改动签名）
# ============================================================


class WorkerApplication(Protocol):
    """W01 Application 的接口。Worker 只依赖它 —— 不碰 HTTP/数据库/机器人 SDK。"""

    async def execute(
        self,
        task_id: UUID,
        operation: Callable[[], Awaitable[str]],
        *,
        occurred_at: datetime,
        correlation_id: str,
        logger: logging.Logger,
    ):
        raise RuntimeError("Protocol declaration is not an implementation")

    def cancel_task(self, task_id: UUID, occurred_at: datetime):
        raise RuntimeError("Protocol declaration is not an implementation")


@dataclass(frozen=True)
class WorkItem:
    task_id: UUID
    correlation_id: str
    operation: Callable[[], Awaitable[str]]

    def __post_init__(self) -> None:
        # [填空 1] 空 correlation 是边界用例。
        # 提示：correlation_id 需要 strip() 后判空，空则 raise ValueError。
        if not self.correlation_id.strip():
            raise ValueError("correlation_id must not be blank")


@dataclass
class _QueuedItem:
    """入队项：业务数据 + 它的 completion Future（提交者 await 的就是它）。"""
    item: WorkItem
    completion: asyncio.Future


# ============================================================
# AsyncTaskWorker
# ============================================================
class WorkerOperationFailed(Exception):
    pass


class WorkerOperationCancelledError(Exception):
    pass

class DuplicateItem(Exception):
    pass

class WorkerOperationCloseError(Exception):
    pass

class WorkerRUNNERNONE(Exception):
    pass


# _EXEC_TIMEOUT_S = 10
_CLOSE_TIMEOUT_S=10
class AsyncTaskWorker:



    def __init__(
        self,
        application: WorkerApplication,
        *,
        clock: Callable[[], datetime],
        logger: logging.Logger,
        max_queue_size: int = 8,
    ) -> None:
        if max_queue_size < 1:
            raise ValueError("max_queue_size must be positive")
        self._application = application
        self._clock = clock
        self._logger = logger
        # —— 状态设计（每条都能从第 5 节行为规则推出来）——
        self._queue = asyncio.Queue(maxsize=max_queue_size)  # 规则 3：有界队列 = 背压
        self._runner: asyncio.Task | None = None             # 规则 1：无 runner 视为未 start
        self._closed = False                                 # 规则 9：关闭后拒绝提交
        self._known: dict[UUID, asyncio.Future] = {}         # 规则 4：task_id → completion（去重）
        self._cancel_requested: set[UUID] = set()            # 规则 6：排队取消登记
        self._current: dict[UUID, asyncio.Task] = {}         # 规则 5：运行中取消要找执行 Task

    @property
    def queue_size(self) -> int:
        return self._queue.qsize()

    @property
    def is_closed(self) -> bool:
        return self._closed



    # --------------------------------------------------------
    # 对外 API（第 5 节冻结签名）
    # --------------------------------------------------------

    async def start(self) -> None:

        """创建命名后台 runner（名字 task-worker），等它跑到第一个挂起点再返回。"""
        # [填空 2] 创建 self._runner = asyncio.create_task(..., name="task-worker")
        #          然后像今天学的 start 语义：用 gather(return_exceptions=True)
        #          等它执行到第一次让位（避免 start 返回时 runner 还没开始跑）。
        if self._closed:
            raise WorkerOperationCloseError("worker is closed")
        if self._runner is None:
            self._runner = asyncio.create_task( self._run_loop(), name="task-worker")
            await asyncio.sleep(0)  # 让位一次：runner 被调度，跑到 queue.get() 挂起 —— start 返回时在岗
            return
        if self._runner.done():
            raise WorkerOperationCloseError("worker runner has stopped")
        # runner 正常运行，重复 start 幂等返回
        return


    async def submit(self, item: WorkItem) -> asyncio.Future:
        """提交任务；队列满时等待（背压不丢任务）；返回 completion Future。"""
        # [填空 3] 三个前置校验（按序）：
        #          a) 未 start（self._runner is None 或 runner.done()）→ 拒绝
        #          b) task_id 已在 self._known → 拒绝（规则 4：不能重复提交）
        #          c) self._closed → 拒绝（规则 9：关闭后拒绝提交）
        if self._runner is None or self._runner.done():
            raise WorkerOperationCloseError
        if item.task_id  in self._known:
            raise DuplicateItem
        if self.is_closed:
            raise WorkerOperationCloseError
        # [填空 4] 创建 completion = loop.create_future()；登记 self._known[task_id]
        #          然后把 _QueuedItem(item, completion) 放进 self._queue ——
        #          队列满时 await put 会挂起 = 背压（今天学的 bounded_submit！）
        queue = self._queue
        completion = asyncio.get_running_loop().create_future()
        self._known[item.task_id] = completion
        # [填空 5] 返回 completion（注意：把 put 放 try/except，失败要撤销登记）
        try:
            await queue.put(_QueuedItem(item,completion))
        except asyncio.CancelledError:
            del self._known[item.task_id]
            raise
        return completion



    def cancel(self, task_id: UUID) -> bool:
        """取消任务。返回 False 表示没找到该 task_id。"""
        # [填空 6] 分支判断：
        #          a) task_id 在 self._current（运行中）→ 取消执行 Task（规则 5）
        #          b) task_id 在 self._known 但不在 _current（排队中）→ 登记进
        #             self._cancel_requested，不要调用 operation（规则 6）
        #          c) 都不在 → return False
        # [填空 7] 运行中取消：真正的「取消传播」交给 runner 侧处理 ——
        #          这里只触发取消请求（cancel()），on_cancel 逻辑在 _execute_one。
        if task_id in self._current:
            self._current[task_id].cancel()
        elif task_id in self._known:
            self._cancel_requested.add(task_id)
            self._application.cancel_task(task_id, occurred_at=self._clock())
        else:
            return False
        return True


    async def close(self, *, cancel_pending: bool = False) -> None:
        # """关闭 Worker。默认排空；cancel_pending=True 取消已知未完成项。"""
        # [填空 8] self._closed = True（此后 submit 拒绝）
        # [填空 9] 若 cancel_pending：对 self._known 里还没完成的项逐个 cancel（规则 8）
        # [填空 10] 向队列投递「结束信号」让 runner 退出；然后像 wait_closed 那样
        #           await runner（超时兜底 + gather(return_exceptions=True) 防取消传染）
        # [填空 11] 重复 close 安全返回（幂等，规则 9）
        if self._closed :
            return
        self._closed = True
        if self._runner is None:
            return
        if cancel_pending:
            for task_id in list(self._known):
                self.cancel(task_id)

        try:
          async with asyncio.timeout(_CLOSE_TIMEOUT_S):  # 给优雅退出设上限
              await self._queue.join()
              await self._queue.put(None)
              await self._runner
              self._runner = None
        except TimeoutError as exc:
            # 超时兜底：
            self._runner.cancel()  # 强制收工
            await asyncio.gather(self._runner, return_exceptions=True)  # 隔着玻璃等，防取消传染
            raise WorkerOperationCloseError(
                "worker did not close within the timeout"
            ) from exc # 转业务报错 + 保留因果链

    # --------------------------------------------------------
    # 内部积木（每一块都是今天学的）
    # --------------------------------------------------------

    async def _run_loop(self) -> None:
        """后台主循环：get → 检查排队取消 → 执行 → task_done → 循环。"""
        # [填空 12] while True:
        #            get 下一项（_QueuedItem）
        #            若 task_id 在 self._cancel_requested → 从 _known 移除、
        #            登记领域取消（completion.set_exception 或记录）、task_done、continue
        #            （规则 6：排队取消绝不调用 operation）
        #            否则调 self._execute_one(...)（执行预算在内部）
        # [填空 13] 退出条件：self._closed 且队列已空 → break（规则 8 排空语义）
        while True:
            item = await self._queue.get()
            if item is None:
                self._queue.task_done()
                break
            task_id = item.item.task_id
            if task_id in self._cancel_requested:
                try:
                    if not item.completion.done():
                        item.completion.set_exception(WorkerOperationCancelledError())
                finally:
                    self._known.pop(task_id, None)
                    self._cancel_requested.discard(task_id)
                    self._queue.task_done()
                continue
            # 隔着玻璃等：子任务被取消（运行中取消）不会传染 runner —— 否则 runner 也死
            sub = asyncio.create_task(
                self._execute_one(item), name=f"execute-{item.item.task_id}"
            )
            await asyncio.gather(sub, return_exceptions=True)





    async def _execute_one(self, queued: _QueuedItem) -> None:
        """执行单项：注册当前 Task → 调 Application.execute（带执行预算）→ 清理。"""
        # [填空 14] 把执行 Task 登记进 self._current[task_id]（规则 5 运行中取消需要它）
        # [填空 15] 执行预算：async with asyncio.timeout(...) 包住
        #           await self._application.execute(...)（今天学的 exec budget）
        # [填空 16] 取消三件套（今天学的 propagate_cancel）：
        #           except CancelledError → on_cancel（调 application.cancel_task
        #           记领域取消，恰好 1 次）→ raise
        #           finally → 清理：_current 移除、completion 处理、task_done
        # [填空 17] operation 异常必须经 completion 传给提交者（规则 7）：
        #           completion.set_exception(...)，且 Worker 继续处理下一项（异常不杀循环）
        task = queued.item
        current_task = asyncio.current_task()
        assert current_task is not None
        self._current[task.task_id] = current_task
        try:
        #     async with asyncio.timeout(_EXEC_TIMEOUT_S):
        #         result = await self._application.execute(task_id=task.task_id, operation=task.operation,
        #                                                   occurred_at=self._clock(), correlation_id=task.correlation_id,
        #                                                   logger=self._logger,)
        #         queued.completion.set_result(result)
        # except TimeoutError as exc:
        #     queued.completion.set_exception(exc)
        # 在 except TimeoutError 之后、except CancelledError 之前，加：
            result = await self._application.execute(task_id=task.task_id, operation=task.operation,
                                                      occurred_at=self._clock(), correlation_id=task.correlation_id,
                                                      logger=self._logger,)
            queued.completion.set_result(result)
        except Exception as exc:
            queued.completion.set_exception(exc) # 规则 7：异常传给提交者
    # 不 raise！异常消化在 _execute_one 内，循环继续 —— 这就是「异常不杀 Worker」
        except asyncio.CancelledError:
            # ① on_cancel：同步调用 cancel_task 记领域取消（恰好 1 次）——你已经做对了
          # self._application.cancel_task(task.task_id,
          #                                        occurred_at=self._clock())
            # ② completion 交代：填「领域取消」异常（不是 cancel_task 的返回值！）
            #    cancel_task 是记账，返回 None；completion 要的是「取消这个事实」——
            #    用异常对象（asyncio.CancelledError() 或自定义领域异常），且幂等保护
          if not queued.completion.done():
            queued.completion.set_exception(WorkerOperationCancelledError())
            # ③ raise：传播 '取消' —— 你丢了！实测 t.cancelled()=False 就是证据
          raise

        finally:
            #  # ① 用 queued.completion（不是 completion！）
            if not queued.completion.done():
                #   # ② 异常对象，不是字符串！
                # **转成稳定异常**——不把原始 ValueError 塞给提交者
                queued.completion.set_exception(WorkerOperationFailed())
            del self._current[task.task_id]
            del self._known[task.task_id]
            self._queue.task_done()







