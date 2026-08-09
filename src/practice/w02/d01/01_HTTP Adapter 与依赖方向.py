from dataclasses import dataclass
from typing import Protocol


class TaskApplication(Protocol):
    def get_task(self, task_id: str) -> dict[str, object]: ...


@dataclass(frozen=True)
class HttpResponse:
    status: int
    body: dict[str, object]


    # 为什么不是 import 一个全局？
    # 依赖注入的雏形——调用方决定传什么，
    # 函数不自己 new（Java 对照：
    # Controller 构造器注入 Service 接口，而非 `new ServiceImpl()`）。
def get_task_adapter(
    application: TaskApplication, task_id: str
) -> HttpResponse:
    # `application.get_task(task_id)`：**调用 Port 方法**，把业务委托出去。
    # 这一行是"翻译"：HTTP 世界的字符串 task_id 直接透传给 Application（真正决定"怎么查"的是实现方）。
    task = application.get_task(task_id)
    return HttpResponse(200, {"task": task})


import unittest


class SpyApplication:
    def __init__(self) -> None:
        self.requested: list[str] = []

    def get_task(self, task_id: str) -> dict[str, object]:
        self.requested.append(task_id)
        return {"task_id": task_id, "status": "pending"}


class AdapterDependencyTest(unittest.TestCase):
    def test_adapter_delegates_without_mutating_result(self) -> None:
        app = SpyApplication()
        response = get_task_adapter(app, "t-101")
        self.assertEqual(["t-101"], app.requested)
        self.assertEqual("pending", response.body["task"]["status"])