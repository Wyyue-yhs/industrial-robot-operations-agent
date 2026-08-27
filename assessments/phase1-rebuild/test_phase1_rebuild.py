# -*- coding: utf-8 -*-
"""D06 补强：15 项验收测试（test_phase1_rebuild.py）

题面 5.7 的 15 项规格 → unittest 实现。D07 补强学习材料，
不改变 D06 评分结论（raw = 0 tests / NOT YET 定格）。

注意：测试 12/13（HTTP 404/422/409）当前会红——
因为 phase1_rebuild.py 的 TaskHttpAdapter.handle 还没有统一异常翻译
（ValueError/TaskNotFound/IdempotencyConflict 直接冒泡）。
测试是验收规格，红 = 代码有 bug，不是测试错。

运行：cd 测评目录 && python3 -m unittest -v
"""
import asyncio
import unittest
from datetime import datetime, timezone
from uuid import UUID

import phase1_rebuild as p

# 固定时钟：配合固定请求 deadline（2026-08-08T03:00）
NOW = datetime(2026, 8, 8, 2, 0, tzinfo=timezone.utc)
DEADLINE = datetime(2026, 8, 8, 3, 0, tzinfo=timezone.utc)
TASK_ID = UUID("00000000-0000-0000-0000-000000000601")

FIXED_REQUEST = {
    "task_id": str(TASK_ID),
    "workstation_id": "WS-06",
    "deadline": "2026-08-08T03:00:00+00:00",
}


def make_task(workstation: str = "WS-06") -> p.Task:
    """构造 Task（status 走默认 pending，workstation 故意带空格验证去空格）。"""
    return p.Task(
        task_id=TASK_ID,
        workstation_id=f" {workstation} ",
        created_at=NOW,
        deadline=DEADLINE,
    )


def make_repo() -> p.Repository:
    return p.Repository()


def make_app() -> tuple[p.Application, p.Repository]:
    repo = make_repo()
    return p.Application(repo, clock=lambda: NOW), repo


def make_http() -> tuple[p.TaskHttpAdapter, p.Application]:
    app, _ = make_app()
    return p.TaskHttpAdapter(app, clock=lambda: NOW), app


# ---------- 1~2 领域模型 ----------
class DomainTests(unittest.TestCase):
    def test_01_workstation_trimmed(self) -> None:
        # [填空 1] make_task() 的 workstation_id 应被去空格 → 'WS-06'
        raise NotImplementedError("填空 1：工作站去空格断言")

    def test_02_blank_and_bad_deadline_rejected(self) -> None:
        # [填空 2] 空工作站 → ValueError；deadline <= created_at → ValueError
        # 提示：Task(..., workstation_id="   ", ...) 和 Task(..., deadline=NOW) 各断言 assertRaises
        raise NotImplementedError("填空 2：空工作站/坏 deadline 拒绝断言")


# ---------- 3~6 Repository ----------
class RepositoryTests(unittest.TestCase):
    def test_03_create_get_duplicate(self) -> None:
        # [填空 3] create → get 返回同一任务；重复 create → TaskConflict
        raise NotImplementedError("填空 3：create/get/重复断言")

    def test_04_missing_task(self) -> None:
        # [填空 4] get(不存在的 task_id) → TaskNotFound
        raise NotImplementedError("填空 4：不存在任务断言")

    def test_05_transition_records_event(self) -> None:
        # [填空 5] task.transition(RUNNING) → save_transition → list_events 长度 1
        # 提示：transition 返回 (updated, event)；save_transition(updated, event)
        raise NotImplementedError("填空 5：转换+事件断言")

    def test_06_stale_transition_rejected(self) -> None:
        # [填空 6] 已 RUNNING 的任务，再用 before=PENDING 的旧事件 save → TaskConflict
        # 提示：先转一次到 RUNNING 存好；再伪造 before=PENDING 的事件 → assertRaises(TaskConflict)
        raise NotImplementedError("填空 6：stale 转换拒绝断言")


# ---------- 7~9 幂等 ----------
class IdempotencyTests(unittest.TestCase):
    def test_07_fingerprint_order_stable(self) -> None:
        # [填空 7] p.fingerprint({"a": 1, "b": 2}) == p.fingerprint({"b": 2, "a": 1})
        # 且两边都是 64 位 hex
        raise NotImplementedError("填空 7：fingerprint 顺序稳定断言")

    def test_08_create_once_and_replay(self) -> None:
        # [填空 8] 首次 create_once(key, fp, task) → (task, True)
        #          同 Key 同 fp 再调 → (task, False)（重放，不创建第二份）
        raise NotImplementedError("填空 8：首次+重放断言")

    def test_09_same_key_diff_request_conflict(self) -> None:
        # [填空 9] 同 Key 不同 fp（改 workstation）→ IdempotencyConflict
        raise NotImplementedError("填空 9：同 Key 不同请求冲突断言")


# ---------- 10 取消 ----------
class CancelTests(unittest.TestCase):
    def test_10_cancel_records_event(self) -> None:
        # [填空 10] Application.cancel(task_id) → 状态 CANCELLED 且 list_events 长度 1
        # 提示：repo.create(task) 先建任务；app.cancel(TASK_ID)
        raise NotImplementedError("填空 10：cancel+事件断言")


# ---------- 11~13 HTTP ----------
class HttpTests(unittest.TestCase):
    def test_11_post_201_then_200(self) -> None:
        # [填空 11] 同一 adapter：POST /tasks 首次 → 201；同 Key 同请求重放 → 200
        # 提示：handle("POST", "/tasks", FIXED_REQUEST, idempotency_key="k1") 调两次
        raise NotImplementedError("填空 11：HTTP 首次 201 / 重放 200 断言")

    def test_12_get_200_and_404(self) -> None:
        # [填空 12] 先 POST 创建 → GET /tasks/{id} → 200；GET 不存在 id → 404
        # ⚠️ 当前会红：handle 无异常翻译，TaskNotFound 冒泡（待修 handle 后绿）
        raise NotImplementedError("填空 12：HTTP 查询 200 + 404 断言")

    def test_13_input_422_and_route_404(self) -> None:
        # [填空 13] POST 缺字段 → 422；DELETE /tasks → 404 ROUTE_NOT_FOUND
        # ⚠️ 422 部分当前会红：ValueError 冒泡（待修 handle 后绿）；404 路由应已绿
        raise NotImplementedError("填空 13：HTTP 输入 422 + 未知路由 404 断言")


# ---------- 14~15 异步 ----------
class AsyncTests(unittest.IsolatedAsyncioTestCase):
    async def test_14_run_success_two_events(self) -> None:
        # [填空 14] async operation 成功 → run 返回 COMPLETED，list_events 长度 2
        # 提示：async def op(): return "ok"；await app.run(TASK_ID, op, timeout_s=0.1)
        raise NotImplementedError("填空 14：async 成功 completed + 2 事件断言")

    async def test_15_run_timeout_failed_two_events(self) -> None:
        # [填空 15] operation sleep 超过 timeout_s → run 返回 FAILED，list_events 长度 2
        # 提示：async def op(): await asyncio.sleep(0.05)；timeout_s=0.001
        raise NotImplementedError("填空 15：async 超时 failed + 2 事件断言")


if __name__ == "__main__":
    unittest.main()
