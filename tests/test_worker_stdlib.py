"""D02：AsyncTaskWorker 验收测试（unittest.IsolatedAsyncioTestCase，纯标准库）。

规格：第 6 节表格（正常 3 / 边界 4 / 失败 1 / 取消 3）。
运行：cd 工程 && PYTHONPATH=src python -m unittest tests.test_worker_stdlib -v
"""

import asyncio
import logging
import unittest
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from industrial_task_service.application import TaskService
from industrial_task_service.domain import TaskStatus
from industrial_task_service.repository import InMemoryTaskRepository
from industrial_task_service.worker import (
    AsyncTaskWorker,
    DuplicateItem,
    WorkItem,
    WorkerOperationCancelledError,
    WorkerOperationCloseError,
    WorkerOperationFailed,
)


class FakeApplication:
    """W01 Application 的测试替身：记录调用，可配置延迟/异常。"""

    def __init__(self) -> None:
        self.executed: list = []          # (task_id, correlation_id) 按执行顺序
        self.cancelled: list = []         # 被 cancel_task 记领域取消的 task_id
        self.execute_delay: float = 0.0   # execute 模拟耗时
        self.raise_exc: Exception | None = None  # execute 抛的异常
        self.execute_started: asyncio.Event | None = None
        self.execute_release: asyncio.Event | None = None

    async def execute(
        self,
        task_id,
        operation,
        *,
        occurred_at,
        correlation_id,
        logger,
    ):
        self.executed.append((task_id, correlation_id))
        if self.raise_exc is not None:
            raise self.raise_exc
        if self.execute_started is not None:
            self.execute_started.set()
        if self.execute_release is not None:
            await self.execute_release.wait()
        elif self.execute_delay:
            await asyncio.sleep(self.execute_delay)
        return "ok"

    def cancel_task(self, task_id, occurred_at):
        self.cancelled.append(task_id)


class WorkerTests(unittest.IsolatedAsyncioTestCase):
    def make_worker(self, *, max_queue_size: int = 8) -> AsyncTaskWorker:
        self.app = FakeApplication()
        return AsyncTaskWorker(
            self.app,
            clock=lambda: datetime.now(timezone.utc),
            logger=logging.getLogger("test"),
            max_queue_size=max_queue_size,
        )

    def make_item(self, correlation: str = "c") -> WorkItem:
        return WorkItem(
            task_id=uuid4(),
            correlation_id=correlation,
            operation=lambda: "done",
        )

    @staticmethod
    def alive_worker_tasks() -> list[asyncio.Task]:
        return [
            task
            for task in asyncio.all_tasks()
            if task is not asyncio.current_task()
            and not task.done()
            and task.get_name().startswith(("task-worker", "execute-"))
        ]

    # ------------------------------------------------------------
    # 正常：成功返回 completion
    # ------------------------------------------------------------
    async def test_success_returns_completion(self) -> None:
        w = self.make_worker()
        await w.start()
        completion = await w.submit(self.make_item())
        result = await asyncio.wait_for(completion, 0.5)
        self.assertEqual(result, "ok")

    # ------------------------------------------------------------
    # 正常：FIFO —— 提交顺序 = 执行顺序
    # ------------------------------------------------------------
    async def test_fifo_order(self) -> None:
        w = self.make_worker()
        self.app.execute_delay = 0.02
        await w.start()
        items = [self.make_item(correlation=f"fifo-{i}") for i in range(3)]
        comps = [await w.submit(it) for it in items]
        await asyncio.wait_for(asyncio.gather(*comps), 1.0)
        got = [corr for _, corr in self.app.executed]
        self.assertEqual(got, ["fifo-0", "fifo-1", "fifo-2"])

    # ------------------------------------------------------------
    # 正常：close 排空 —— 已提交任务在关闭前全部完成
    # ------------------------------------------------------------
    async def test_close_drains(self) -> None:
        w = self.make_worker()
        self.app.execute_delay = 0.02
        await w.start()
        comps = [await w.submit(self.make_item(correlation=f"d{i}")) for i in range(3)]
        await w.close()
        for c in comps:
            await asyncio.wait_for(c, 0.5)
        self.assertEqual(len(self.app.executed), 3)

    # ------------------------------------------------------------
    # 边界：未 start 提交 → 拒绝
    # ------------------------------------------------------------
    async def test_submit_before_start_raises(self) -> None:
        w = self.make_worker()
        with self.assertRaises(WorkerOperationCloseError):
            await w.submit(self.make_item())

    # ------------------------------------------------------------
    # 边界：空 correlation → WorkItem 构造拒绝
    # ------------------------------------------------------------
    async def test_blank_correlation_raises(self) -> None:
        with self.assertRaises(ValueError):
            WorkItem(task_id=uuid4(), correlation_id="  ", operation=lambda: "x")

    # ------------------------------------------------------------
    # 边界：重复 task_id → 第二次提交拒绝
    # ------------------------------------------------------------
    async def test_duplicate_task_id_raises(self) -> None:
        w = self.make_worker()
        self.app.execute_delay = 0.3    # 任务慢，_known 还没清，防竞态
        await w.start()
        tid = uuid4()
        await w.submit(WorkItem(task_id=tid, correlation_id="a", operation=lambda: "x"))
        with self.assertRaises(DuplicateItem):
            await w.submit(WorkItem(task_id=tid, correlation_id="b", operation=lambda: "x"))
        await w.close()

    # ------------------------------------------------------------
    # 边界：关闭后提交 → 拒绝
    # ------------------------------------------------------------
    async def test_submit_after_close_raises(self) -> None:
        w = self.make_worker()
        await w.start()
        await w.close()
        with self.assertRaises(WorkerOperationCloseError):
            await w.submit(self.make_item())

    # ------------------------------------------------------------
    # 失败：operation 异常传给提交者，且 Worker 继续处理下一项（规则 7）
    # ------------------------------------------------------------
    async def test_operation_error_propagates(self) -> None:
        w = self.make_worker()
        self.app.raise_exc = ValueError("boom")
        await w.start()
        bad = await w.submit(self.make_item(correlation="bad"))
        with self.assertRaises(ValueError):
            await asyncio.wait_for(bad, 0.5)

        self.app.raise_exc = None
        good = await w.submit(self.make_item(correlation="good"))
        result = await asyncio.wait_for(good, 0.5)
        self.assertEqual(result, "ok")
        await w.close()

    # ------------------------------------------------------------
    # 取消：运行中取消 —— on_cancel 记领域取消恰好 1 次
    # ------------------------------------------------------------
    async def test_cancel_running(self) -> None:
        w = self.make_worker()
        self.app.execute_delay = 0.5     # 任务挂住，方便取消
        await w.start()
        item = self.make_item(correlation="running")
        completion = await w.submit(item)
        await asyncio.sleep(0.1)         # 确保在执行中（_current 已登记）
        cancelled = w.cancel(item.task_id)
        self.assertTrue(cancelled)
        with self.assertRaises(WorkerOperationCancelledError):
            await asyncio.wait_for(completion, 0.5)
        self.assertEqual(len(self.app.cancelled), 0)   # 运行中取消由 Application.execute 记录领域终态
        await w.close()

    async def test_real_application_records_running_cancellation_once(self) -> None:
        occurred_at = datetime.now(timezone.utc)
        application = TaskService(InMemoryTaskRepository())
        domain_task = application.create_task(
            "ws-cancel-integration",
            occurred_at + timedelta(hours=1),
            occurred_at,
            0,
        )
        worker = AsyncTaskWorker(
            application,
            clock=lambda: occurred_at,
            logger=logging.getLogger("test-real-cancellation"),
        )
        operation_started = asyncio.Event()

        async def blocking_operation() -> str:
            operation_started.set()
            await asyncio.Event().wait()
            return "unreachable"

        await worker.start()
        completion = await worker.submit(
            WorkItem(
                task_id=domain_task.task_id,
                correlation_id="real-running-cancel",
                operation=blocking_operation,
            )
        )
        await asyncio.wait_for(operation_started.wait(), 0.5)

        self.assertTrue(worker.cancel(domain_task.task_id))
        with self.assertRaises(WorkerOperationCancelledError):
            await asyncio.wait_for(completion, 0.5)
        await worker.close()

        self.assertEqual(
            application.get(domain_task.task_id).status,
            TaskStatus.CANCELLED,
        )
        transitions = [
            (event.from_status, event.to_status)
            for event in application.list_events(domain_task.task_id)
        ]
        self.assertEqual(
            transitions,
            [
                (TaskStatus.PENDING, TaskStatus.APPROVED),
                (TaskStatus.APPROVED, TaskStatus.RUNNING),
                (TaskStatus.RUNNING, TaskStatus.CANCELLED),
            ],
        )

    # ------------------------------------------------------------
    # 取消：排队取消 —— operation 绝不执行（规则 6）
    # ------------------------------------------------------------
    async def test_cancel_queued(self) -> None:
        w = self.make_worker()
        self.app.execute_delay = 0.2
        await w.start()
        first = self.make_item(correlation="first")
        await w.submit(first)            # 占住执行位
        second = self.make_item(correlation="second")
        comp2 = await w.submit(second)   # second 排队中
        cancelled = w.cancel(second.task_id)
        self.assertTrue(cancelled)
        # first 要 0.2s 才做完，second 才会被 runner 消费——多等一会
        with self.assertRaises(WorkerOperationCancelledError):
            await asyncio.wait_for(comp2, 1.5)
        await asyncio.sleep(0.3)         # 等 first 做完
        corr_executed = [c for _, c in self.app.executed]
        self.assertNotIn("second", corr_executed)   # operation 从未执行
        await w.close()

    # ------------------------------------------------------------
    # 取消：close(cancel_pending=True) 后无孤儿 Task（规则 10）
    # ------------------------------------------------------------
    async def test_close_cancel_pending_no_orphan(self) -> None:
        w = self.make_worker()
        self.app.execute_delay = 0.5
        await w.start()
        comps = [await w.submit(self.make_item(correlation=f"p{i}")) for i in range(3)]
        await w.close(cancel_pending=True)
        for completion in comps:
            with self.assertRaises(WorkerOperationCancelledError):
                await completion
        self.assertEqual(self.alive_worker_tasks(), [])

    async def test_cancelled_completion_does_not_kill_runner(self) -> None:
        w = self.make_worker()
        started = asyncio.Event()
        release = asyncio.Event()
        self.app.execute_started = started
        self.app.execute_release = release

        await w.start()
        first = self.make_item(correlation="first")
        first_completion = await w.submit(first)
        await asyncio.wait_for(started.wait(), 0.5)

        queued = self.make_item(correlation="cancelled-waiter")
        queued_completion = await w.submit(queued)
        self.assertTrue(queued_completion.cancel())
        self.assertTrue(w.cancel(queued.task_id))

        following = self.make_item(correlation="following")
        following_completion = await w.submit(following)
        release.set()

        self.assertEqual(await asyncio.wait_for(first_completion, 0.5), "ok")
        with self.assertRaises(asyncio.CancelledError):
            await queued_completion
        self.assertEqual(await asyncio.wait_for(following_completion, 0.5), "ok")
        await w.close()

        executed = [correlation for _, correlation in self.app.executed]
        self.assertNotIn("cancelled-waiter", executed)
        self.assertIn("following", executed)
        self.assertEqual(self.alive_worker_tasks(), [])

    async def test_start_twice_has_one_runner(self) -> None:
        w = self.make_worker()
        await w.start()
        await w.start()
        task_workers = [
            task
            for task in self.alive_worker_tasks()
            if task.get_name() == "task-worker"
        ]
        self.assertEqual(len(task_workers), 1)

        await w.close()
        self.assertEqual(self.alive_worker_tasks(), [])

    async def test_close_before_start_and_repeat_are_safe(self) -> None:
        w = self.make_worker()
        await w.close()
        await w.close()

        self.assertTrue(w.is_closed)
        with self.assertRaises(WorkerOperationCloseError):
            await w.start()
        with self.assertRaises(WorkerOperationCloseError):
            await w.submit(self.make_item())
        self.assertEqual(self.alive_worker_tasks(), [])

    async def test_submit_waits_when_queue_is_full(self) -> None:
        w = self.make_worker(max_queue_size=1)
        started = asyncio.Event()
        release = asyncio.Event()
        self.app.execute_started = started
        self.app.execute_release = release

        await w.start()
        first_completion = await w.submit(self.make_item(correlation="running"))
        await asyncio.wait_for(started.wait(), 0.5)
        queued_completion = await w.submit(self.make_item(correlation="queued"))
        self.assertEqual(w.queue_size, 1)

        blocked_submit = asyncio.create_task(
            w.submit(self.make_item(correlation="backpressured")),
            name="submit-backpressured",
        )
        await asyncio.sleep(0)
        self.assertFalse(blocked_submit.done())

        release.set()
        backpressured_completion = await asyncio.wait_for(blocked_submit, 0.5)
        await w.close()

        results = await asyncio.gather(
            first_completion,
            queued_completion,
            backpressured_completion,
        )
        self.assertEqual(results, ["ok", "ok", "ok"])
        self.assertEqual(self.alive_worker_tasks(), [])
        await asyncio.wait_for(w._queue.join(), 0.1)


if __name__ == "__main__":
    unittest.main()
