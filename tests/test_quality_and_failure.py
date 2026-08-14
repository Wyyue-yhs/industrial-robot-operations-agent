# -*- coding: utf-8 -*-
"""D05：质量与失败注入测试（9 项，unittest 纯标准库）。

教程第 6 节 9 项验收测试：
1 测试总数≥25、异步≥5
2 参考源码通过质量门禁
3 placeholder 可检测
4 静默 except 可检测
5 硬编码 secret 可检测
6 HTTP RepositoryFailure 脱敏 503
7 幂等提交失败无部分状态
8 Worker operation 异常到达调用者
9 cancel_pending 后无命名 Task

运行：cd 工程 && PYTHONPATH=src python -m unittest tests.test_quality_and_failure -v
"""
import asyncio
import logging
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import UUID, uuid4

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# [填空 1] 把 scripts/ 加进 sys.path 才能 import quality_gate
# 为什么：quality_gate.py 不在 src 包（PYTHONPATH=src 管不到它），
# 必须手动把 scripts/ 目录加进 Python 的模块搜索路径（sys.path）。
# PROJECT_ROOT = Path(__file__).resolve().parents[1] 就是工程根（tests 的上级）。
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))
import quality_gate  # noqa: E402

# [填空 2] import 被测对象
# 为什么：src 包靠运行命令 PYTHONPATH=src 找到，直接 from industrial_task_service.xxx import ...
from industrial_task_service.domain import parse_inspection_task  # noqa: E402
from industrial_task_service.errors import RepositoryFailure  # noqa: E402
from industrial_task_service.http_adapter import (  # noqa: E402
    HttpRequest,
    TaskHttpAdapter,
)
from industrial_task_service.idempotency import (  # noqa: E402
    InMemoryIdempotentTaskRepository,
    request_fingerprint,
)
from industrial_task_service.worker import (  # noqa: E402
    AsyncTaskWorker,
    WorkerOperationCancelledError,
    WorkItem,
)


# ---------- 共用素材（已学积木，参考既有测试） ----------
NOW = datetime.now(timezone.utc)


def payload(*, retry_limit: int = 1) -> dict:
    """InspectionTask 合法 payload（参考 test_idempotency_stdlib 的 payload）。"""
    return {
        "workstation_id": "WS-03",
        "priority": "normal",
        "retry_limit": retry_limit,
        "deadline": (NOW + timedelta(hours=1)).isoformat(),
    }


def make_task(*, task_id: UUID | None = None) -> object:
    """构造 InspectionTask（parse_inspection_task 是 D01 学过的解析入口）。"""
    return parse_inspection_task(
        {**payload(), "task_id": str(task_id or uuid4())}, created_at=NOW
    )


# ---------- 测试 1~2：门禁指标与整体通过 ----------
class GateMetricTests(unittest.TestCase):
    def test_01_inventory_meets_minimums(self) -> None:
        # [填空 3] 为什么断言 ≥25/≥5：教程 5.2 门槛——数量是地板不是天花板；
        # test_inventory 返回 (同步数, 异步数)，实测 78/28 远超门槛。
        sync_tests, async_tests = quality_gate.test_inventory(
            (PROJECT_ROOT / "tests",)
        )
        total = sync_tests + async_tests
        self.assertGreaterEqual(total, 25)
        self.assertGreaterEqual(async_tests, 5)

    def test_02_gate_passes_on_project(self) -> None:
        # [填空 4] 为什么 == ()：run_quality_gate 返回 failures 元组，
        # 空元组 = 门禁在真实工程上零失败（failures=0 才放行）。
        self.assertEqual(quality_gate.run_quality_gate(PROJECT_ROOT), ())


# ---------- 测试 3~5：门禁发现能力（构造临时文件） ----------
class GateDetectionTests(unittest.TestCase):
    def _scan(self, source: str) -> list:
        """把源码写进临时 .py，跑 scan_sources，返回 issues。"""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "sample.py").write_text(source, encoding="utf-8")
            return list(quality_gate.scan_sources([root]))

    def test_03_detects_placeholder(self) -> None:
        # [填空 5]  是 PLACEHOLDER_TOKENS 之一；scan_sources 逐行扫描命中 →
        # issue.code == "PLACEHOLDER"（占位 = 未完成工作，门禁必须报）。
        issues = self._scan("# TODO: finish later\nx = 1\n")
        self.assertTrue(any(i.code == "PLACEHOLDER" for i in issues))

    def test_04_detects_silent_except(self) -> None:
        # [填空 6] except: pass = ExceptHandler 且 body 只有 Pass →
        # 吞异常 = 静默忽略，门禁报 EXCEPT_PASS。
        issues = self._scan("try:\n    run()\nexcept:\n    pass\n")
        self.assertTrue(any(i.code == "EXCEPT_PASS" for i in issues))

    def test_05_detects_secret(self) -> None:
        # [填空 7] password = "real" 命中 SECRET_PATTERN（敏感名=常量字符串；
        # replace-me/example 会被负向断言排除，所以别用它们当样本）。
        issues = self._scan('password = "real-secret"\n')
        self.assertTrue(any(i.code == "SECRET" for i in issues))


# ---------- 测试 6~7：失败注入（真实边界） ----------
class FakeApplication:
    """http_adapter 的 TaskApplication 替身：可注入失败。"""

    def __init__(self, *, fail: Exception | None = None) -> None:
        self._fail = fail

    def get(self, task_id: UUID):
        if self._fail is not None:
            raise self._fail
        raise RuntimeError("not used")


class HttpAdapterFailureTests(unittest.TestCase):
    def test_06_repository_failure_redacted_503(self) -> None:
        # [填空 8] 为什么断言"脱敏"而不只断言 503：handle 的异常翻译是
        # RepositoryFailure → _error(503, "SERVICE_UNAVAILABLE", "service unavailable")
        # 固定文案——根因（db down）绝不能进响应体。
        app = FakeApplication(fail=RepositoryFailure("db down"))
        adapter = TaskHttpAdapter(app, clock=lambda: NOW)
        response = adapter.handle(HttpRequest("GET", f"/tasks/{uuid4()}"))
        self.assertEqual(response.status_code, 503)
        self.assertNotIn("db down", str(response.body))


class IdempotencyFailureTests(unittest.TestCase):
    def test_07_idempotency_no_partial_state(self) -> None:
        # [填空 9] 为什么断言 (0, 0)：before_commit 在写入前抛错 =
        # 提交失败 = 不该有任何部分状态（任务 0、幂等记录 0）；
        # 只断言"抛了"不知道状态脏没脏，这是 D03 回滚测试的核心。
        def fail() -> None:
            raise RuntimeError("injected commit failure")

        repo = InMemoryIdempotentTaskRepository(before_commit=fail)
        with self.assertRaises(RuntimeError):
            repo.create_once(
                key="request-502",
                fingerprint=request_fingerprint(payload()),
                task=make_task(),
                response_body={},
            )
        self.assertEqual((repo.task_count, repo.record_count), (0, 0))


# ---------- 测试 8~9：异步失败 ----------
class FakeWorkerApp:
    """WorkerApplication 最小替身：execute 真正执行 operation。

    为什么支持 async/sync 两种：测试 8 的 operation 是同步抛错函数，
    测试 9 的 operation 是 async 阻塞协程——替身要能 await 协程结果，
    否则 async operation 返回的协程对象永远不会被 await（RuntimeWarning）。
    """

    async def execute(self, **kwargs):
        result = kwargs["operation"]()
        if asyncio.iscoroutine(result):
            result = await result
        return result

    def cancel_task(self, task_id, occurred_at):
        # WorkerApplication Protocol 要求：取消时记录领域取消。
        # 替身只记账，不做事（真实取消逻辑在 worker 的 close/cancel 里）。
        pass


class AsyncFailureTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self.worker = AsyncTaskWorker(
            FakeWorkerApp(),
            clock=lambda: datetime.now(timezone.utc),
            logger=logging.getLogger("test"),
            max_queue_size=8,
        )
        await self.worker.start()

    async def asyncTearDown(self) -> None:
        await self.worker.close(cancel_pending=True)

    def _item(self, operation) -> WorkItem:
        return WorkItem(task_id=uuid4(), correlation_id="d05", operation=operation)

    def _alive_named(self) -> list:
        """存活且名字以 task-worker / execute- 开头的 Task（孤儿 = 没清干净）。"""
        return [
            task
            for task in asyncio.all_tasks()
            if task is not asyncio.current_task()
            and not task.done()
            and task.get_name().startswith(("task-worker", "execute-"))
        ]

    async def test_08_operation_error_reaches_caller(self) -> None:
        # [填空 10] 为什么断言 RuntimeError：_execute_one 用 set_exception 把
        # operation 的异常原样传给 completion——提交者必须收到失败信号，
        # 不能吞掉（吞 = Worker 假装成功）。
        def boom() -> None:
            raise RuntimeError("boom")

        completion = await self.worker.submit(self._item(boom))
        with self.assertRaises(RuntimeError):
            await completion

    async def test_09_cancel_pending_no_orphan(self) -> None:
        # [填空 11] 为什么断言 WorkerOperationCancelledError 而不是 cancelled()：
        # 你的 worker 三件套里 cancel 后 completion 是 set_exception(WorkerOperationCancelledError)，
        # 所以断言「await completion 抛它」= 取消事实到达调用者；
        # 再查 task-worker/execute- 命名 Task 清空 = 无孤儿（无泄漏）。
        # 为什么用 Event 门控而不是 sleep(0)：sleep(0) 只让位一轮，blocked 可能还没开始
        # 执行，cancel 时它还在排队没人取消 → join 挂起超时；started.set() 是 happens-before
        # 证据——"确实在运行中"是证明的，不是猜的（单元 6 双 Event 门控）。
        started = asyncio.Event()

        async def blocked() -> None:
            started.set()
            await asyncio.sleep(3600)

        completion = await self.worker.submit(self._item(blocked))
        await asyncio.wait_for(started.wait(), 1.0)
        await self.worker.close(cancel_pending=True)
        with self.assertRaises(WorkerOperationCancelledError):
            await completion
        self.assertEqual(self._alive_named(), [])


if __name__ == "__main__":
    unittest.main()
