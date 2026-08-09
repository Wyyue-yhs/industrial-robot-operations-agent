# tests/test_http_adapter_stdlib.py
# W02-D01 独立实现测试骨架（填空式）
#
# 规格：第 6 节"10 项标准库测试矩阵"必须全部覆盖。
# 用 unittest（标准库），不装 pytest。
# 运行：
#   export PYTHONPATH="$PWD/src"
#   python -m unittest tests.test_http_adapter_stdlib -v
#
# 填空规则：把每一处 `_TODO(N)` 替换成你的实现。
# 先想清楚这个用例要证明什么（断言意图在 docstring 里），再写断言。

import unittest
from datetime import datetime, timezone
from uuid import uuid4



from industrial_task_service.http_adapter import (
    HttpRequest,
    HttpResponse,
    TaskHttpAdapter,
)
from industrial_task_service.domain import (
    InspectionTask,
    Priority,
    TaskStatus,
    event_to_dict,
    task_to_dict,

)
from industrial_task_service.errors import (
    DuplicateTask,
    RepositoryFailure,
    TaskConflict,
    TaskNotFound,
)


def _TODO(n: int):
    raise NotImplementedError(f"[填空 {n}]")


NOW = datetime(2026, 8, 3, 1, 0, tzinfo=timezone.utc)


class FakeApplication:
    """替身 Application（不碰真实 Repository）。

    W01 的 Application 是数据库背书的；测试里换成内存替身，
    这正是"端口注入"的威力——Adapter 感知不到差别。
    需要记录"被调用了没有/几次"，用来断言"路由不调用 Service"。
    """

    def __init__(self) -> None:
        self.tasks: dict = {}
        self.events: dict = {}
        self.calls: list[str] = []
        self.failure: Exception | None = None

    def create_task(self, workstation_id, deadline, created_at, retry_limit,
                    task_id=None, priority=Priority.NORMAL):
        self.calls.append("create_task")
        # [填空 A] 构造 InspectionTask 存入 self.tasks 并返回
        # 提示：领域类 InspectionTask(...) 是 frozen dataclass，
        #       构造时校验会帮你拦住非法输入（这正是"委托领域校验"）
        if task_id is None:
            task_id = uuid4()
        task = InspectionTask(workstation_id=workstation_id, deadline=deadline, created_at=created_at,
                              retry_limit=retry_limit, task_id=task_id, priority=priority, )
        self.tasks[task.task_id] = task
        self.events[task.task_id] = []
        return task

    def get(self, task_id):
        self.calls.append("get")
        if self.failure is not None:
            raise self.failure
        # [填空 B] 不存在抛 TaskNotFound，存在返回任务
        if not self.tasks.get(task_id) :
          raise TaskNotFound(task_id)
        return self.tasks.get(task_id)


    def cancel_task(self, task_id, occurred_at):
        self.calls.append("cancel_task")
        # [填空 C] 用领域方法 task.transition_to(TaskStatus.CANCELLED, occurred_at)
        #         返回 (task, event)，并保存 event
        if not self.tasks.get(task_id) :
          raise TaskNotFound(task_id)
        task = self.tasks.get(task_id)
        updated_task, event = task.transition_to(TaskStatus.CANCELLED, occurred_at)
        self.tasks[task_id] = updated_task
        self.events[task_id] = self.events.get(task_id,[])+ [event]

        return (updated_task, event)

    def list_events(self, task_id):
        self.calls.append("list_events")
        if not self.tasks.get(task_id):
            raise TaskNotFound(task_id)
        # [填空 D] 返回该任务的事件列表（没有则空列表）
        self_events_get = self.events.get(task_id,[])
        return self_events_get


class HttpAdapterTests(unittest.TestCase):
    def setUp(self):
        self.app = FakeApplication()
        self.adapter = TaskHttpAdapter(self.app, clock=lambda: NOW)
        self.task_id = str(uuid4())

    # 1. liveness 不访问 Application
    def test_liveness_does_not_call_application(self):
        """GET /health/live -> 200 {"status":"ok"}，且 app.calls 必须为空。"""
        # [填空 1] 构造 HttpRequest("GET", "/health/live") 并 handle
        # 断言：状态码 200、body == {"status": "ok"}、self.app.calls == []
        response   = self.adapter.handle(HttpRequest("GET", "/health/live"))
        self.assertEqual(response .status_code, 200)
        self.assertEqual(response .body, {"status": "ok"})
        self.assertEqual(self.app.calls, [])


    # 2. 创建委托 W01 Application
    def test_create_delegates_to_application(self):
        """POST /tasks 合法 body -> 201 {"task": TaskDict}，且 app 被调用。"""
        body = {
            "workstation_id": "ws-01",
            "deadline": "2026-08-04T01:00:00Z",
            "priority": "normal",
            "retry_limit": 1,
        }
        # [填空 2] handle 后断言：
        #   状态码 201、body["task"]["workstation_id"] == "ws-01"、
        #   "create_task" 在 self.app.calls 里
        response = self.adapter.handle(HttpRequest("POST", "/tasks",body))
        self.assertEqual(response .status_code, 201)
        self.assertEqual(response.body["task"]["workstation_id"], "ws-01")
        self.assertIn("create_task",self.app.calls)


    # 3. 查询返回稳定 TaskDict
    def test_get_returns_stable_task_dict(self):
        """GET /tasks/{id} -> 200 {"task": TaskDict}，字段与 W01 序列化一致。"""
        # [填空 3] 先建一个任务（直接走 self.app.create_task 塞进去），
        # 再 GET，断言 status_code 200 且 body["task"] == task_to_dict(任务)
        task = self.app.create_task(
            workstation_id="ws-01",
            deadline=datetime(2026, 8, 4, 1, 0, tzinfo=timezone.utc),
            priority=Priority.NORMAL,
            retry_limit=1,
            task_id=None,
            created_at=NOW,
        )
        task_dict = task_to_dict(task)
        response = self.adapter.handle(HttpRequest("GET", f"/tasks/{task.task_id}"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.body["task"], task_dict)


    # 4. 取消同时返回 TaskEvent
    def test_cancel_returns_task_and_event(self):
        """POST /tasks/{id}/cancel -> 200，body 同时有 task 和 event。"""
        # [填空 4] 建任务 -> cancel ->
        # 断言 body["task"]["status"] == "cancelled"、
        #         body["event"]["to_status"] == "cancelled"
        task = self.app.create_task(
            workstation_id="ws-01",
            deadline=datetime(2026, 8, 4, 1, 0, tzinfo=timezone.utc),
            priority=Priority.NORMAL,
            retry_limit=1,
            task_id=None,
            created_at=NOW,
        )



        response = self.adapter.handle(HttpRequest("POST", f"/tasks/{task.task_id}/cancel"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.body["task"]["status"], "cancelled")
        self.assertEqual(response.body["event"]["to_status"], "cancelled")

    # 5. 事件按列表序列化
    def test_events_serialize_as_list(self):
        """GET /tasks/{id}/events -> 200 {"events": [EventDict]}。"""
        # [填空 5] 建任务 -> cancel 一次（产生一个事件）-> GET events，
        # 断言 body["events"] 是 list 且 len == 1
        task = self.app.create_task(
            workstation_id="ws-01",
            deadline=datetime(2026, 8, 4, 1, 0, tzinfo=timezone.utc),
            priority=Priority.NORMAL,
            retry_limit=1,
            task_id=None,
            created_at=NOW,
        )
        response = self.adapter.handle(HttpRequest("POST", f"/tasks/{task.task_id}/cancel"))
        response = self.adapter.handle(HttpRequest("GET", f"/tasks/{task.task_id}/events"))
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.body["events"], list)  # 必须是 list
        self.assertEqual(len(response.body["events"]), 1)  # 恰好 1 个事件

    # 6. 坏 UUID 和缺字段为 422
    def test_invalid_uuid_and_missing_fields_are_422(self):
        """GET /tasks/not-a-uuid -> 422；POST /tasks 缺字段 -> 422。"""
        # [填空 6] 两个请求都断言 status_code == 422、
        #         body["error"]["code"] == "INVALID_INPUT"
        task_id="abc"
        response = self.adapter.handle(HttpRequest("GET", f"/tasks/{task_id}"))
        self.assertEqual(response.status_code, 422)
        self.assertEqual(response.body["error"]["code"], "INVALID_INPUT")
        body = {
            "workstation_id": "ws-01",
        }
        response = self.adapter.handle(HttpRequest("POST", "/tasks", body))
        self.assertEqual(response.status_code, 422)
        self.assertEqual(response.body["error"]["code"], "INVALID_INPUT")

    # 7. 不存在任务为 404
    def test_missing_task_is_404(self):
        """GET /tasks/{随机uuid} -> 404 TASK_NOT_FOUND。"""
        # [填空 7]
        task_uuid = uuid4()
        response = self.adapter.handle(HttpRequest("GET", f"/tasks/{task_uuid}"))
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.body["error"]["code"], "TASK_NOT_FOUND")

    # 8. 冲突为 409、Repository 故障为 503
    def test_conflict_is_409_and_repository_failure_is_503(self):
        """触发 TaskConflict -> 409 TASK_CONFLICT；
        RepositoryFailure -> 503 SERVICE_UNAVAILABLE。"""
        # [填空 8] 提示：让 FakeApplication 抛对应异常，再 handle 断言状态码
        # 场景 1：TaskConflict → 409
        self.app.failure = TaskConflict("conflict")  # 打开故障开关
        response = self.adapter.handle(HttpRequest("GET", f"/tasks/{self.task_id}"))
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.body["error"]["code"], "TASK_CONFLICT")

        # 场景 2：RepositoryFailure → 503（同样的模式，换异常类型）
        self.app.failure = RepositoryFailure("db down")
        response = self.adapter.handle(HttpRequest("GET", f"/tasks/{self.task_id}"))
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.body["error"]["code"], "SERVICE_UNAVAILABLE")

    # 9. 未知异常 500 且不泄漏 secret
    def test_unexpected_error_is_500_and_sanitized(self):
        """FakeApplication 抛 RuntimeError("secret=do-not-leak") -> 500，
        且响应 body 里绝不能出现 "secret" 字样。"""
        # [填空 9] 提示：给 self.app.failure 赋值，让 get 抛它，
        # 断言 status_code == 500 且 "secret" not in str(response.body)
        self.app.failure = RuntimeError("secret=do-not-leak")
        response = self.adapter.handle(HttpRequest("GET", f"/tasks/{self.task_id}"))
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.body["error"]["code"], "INTERNAL_ERROR")
        self.assertNotIn("secret", str(response.body))  # ← 脱敏的灵魂断言！

    # 10. 未知路由 404 且不调用 Service
    def test_unknown_route_is_404_and_does_not_call_service(self):
        """GET /nope -> 404 ROUTE_NOT_FOUND，且 self.app.calls 为空。"""
        response = self.adapter.handle(HttpRequest("GET", "/nope"))
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.body["error"]["code"], "ROUTE_NOT_FOUND")
        self.assertEqual(self.app.calls, [])  # ← 灵魂：未知路由不该碰 Application

    def _example_liveness_response(self) -> None:
        response = self.adapter.handle(HttpRequest("GET", "/health/live"))
        self.assertEqual((response.status_code, response.body), (200, {"status": "ok"}))

    def _example_invalid_uuid_is_422(self) -> None:
        response = self.adapter.handle(HttpRequest("GET", "/tasks/not-a-uuid"))
        self.assertEqual(response.status_code, 422)

    def _example_unexpected_error_is_sanitized(self) -> None:
        self.app.failure = RuntimeError("secret=do-not-leak")
        response = self.adapter.handle(HttpRequest("GET", f"/tasks/{self.task_id}"))
        self.assertEqual(response.status_code, 500)
        self.assertNotIn("secret", str(response.body))

if __name__ == "__main__":
    unittest.main()
