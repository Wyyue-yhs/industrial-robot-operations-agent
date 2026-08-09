# src/industrial_task_service/http_adapter.py
# W02-D01 独立实现骨架（填空式）
#
# 对接 W01 领域层（不可修改）：
#   from .domain import Priority, event_to_dict, task_to_dict
#   from .errors import (DuplicateTask, RepositoryFailure, TaskConflict, TaskNotFound)
#
# 填空规则：把每一处 `_TODO(N)` 替换成你的实现（_TODO 会抛 NotImplementedError）。
# 提示都写在注释里，先想清楚"做什么 + 为什么"，再动手。
# 填完的验收：python -m unittest tests.test_http_adapter_stdlib -v 全部通过。

from dataclasses import dataclass, field
from datetime import datetime
from typing import Callable, Mapping, Protocol
from uuid import UUID, uuid4

from .domain import Priority, event_to_dict, task_to_dict
from .errors import (
    DuplicateTask,
    RepositoryFailure,
    TaskConflict,
    TaskNotFound,
)


def _TODO(n: int):
    """填空占位符：运行到这里就报错，提醒你第 n 个空还没填。"""
    raise NotImplementedError(f"[填空 {n}]")


@dataclass(frozen=True)
class HttpRequest:
    """HTTP 请求的领域表示：method + path + body。"""
    method: str
    path: str
    body: Mapping[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class HttpResponse:
    """HTTP 响应的领域表示：状态码 + 可 JSON 序列化的 body。"""
    status_code: int
    body: Mapping[str, object]


class TaskApplication(Protocol):
    """Application 端口协议（W01 定义）。
    注意：Adapter 只依赖这个 Protocol，不导入任何具体 Repository——
    这就是"依赖倒置"，路由不知道背后是 SQLAlchemy 还是内存字典。
    """

    def create_task(
        self,
        workstation_id: str,
        deadline: datetime,
        created_at: datetime,
        retry_limit: int,
        task_id=None,
        priority: Priority = Priority.NORMAL,
    ):
        raise RuntimeError("Protocol declaration is not an implementation")

    def get(self, task_id: UUID):
        raise RuntimeError("Protocol declaration is not an implementation")

    def cancel_task(self, task_id: UUID, occurred_at: datetime):
        raise RuntimeError("Protocol declaration is not an implementation")

    def list_events(self, task_id: UUID):
        raise RuntimeError("Protocol declaration is not an implementation")


def _error(status_code: int, code: str, message: str) -> HttpResponse:
    """构造固定错误结构。

    规格（冻结契约，来自第 5 节）：
        {"error": {"code": "...", "message": "..."}}
    所有错误响应都必须长这样，前端才能稳定解析。
    """
    return HttpResponse(
        status_code,
        # [填空 1] 返回固定结构 {"error": {"code": code, "message": message}}
        {"error": {"code": code, "message": message}},
    )


def _parse_aware_datetime(raw: object, field_name: str) -> datetime:
    """把请求里的 ISO-8601 字符串解析成带时区的 datetime。

    三个实测铁证之一（速查卡第 3 条）：
    `datetime.fromisoformat()` 接受 naive datetime（无时区），
    所以解析之后必须检查 `utcoffset()`——否则会放行"裸时间"。
    """
    if not isinstance(raw, str):
        raise ValueError(f"{field_name} must be an ISO-8601 string")
    # [填空 2] 处理 "Z" 结尾：RFC3339 里 "2026-08-03T01:00:00Z"，
    # 而 fromisoformat 不认 "Z"，需要先把末尾的 Z 替换成 "+00:00"
    # 提示：raw 是 str，用切片 raw[:-1] 去掉最后一个字符，再拼 "+00:00"
    # normalized = raw

    try:
        value = datetime.fromisoformat(raw.replace("Z","+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field_name} must be valid ISO-8601") from exc
    # [填空 3] 校验"必须带时区"：
    # tzinfo 为 None，或 utcoffset() 为 None，都算 naive，要拒绝
    if value.utcoffset() is  None or value.tzinfo is None:
        raise ValueError(f"{field_name} must be timezone-aware")
    return value


class TaskHttpAdapter:
    """HTTP 语义适配器：把 HttpRequest 翻译成领域调用，再把结果翻译成 HttpResponse。"""

    def __init__(
        self,
        application: TaskApplication,
        clock: Callable[[], datetime],
    ) -> None:
        self._application = application
        self._clock = clock

    @staticmethod
    def _segments(path: str) -> list[str]:
        """把 /tasks/{task_id}/cancel 拆成 ["tasks", "<task_id>", "cancel"]。

        path.split("/") 会产生空串（开头和结尾的斜杠），过滤掉。
        """
        return [segment for segment in path.split("/") if segment]

    @staticmethod
    def _uuid(raw: str) -> UUID:
        """字符串 -> UUID；失败抛 ValueError（最终会映射成 422）。"""
        try:
            return UUID(raw)
        except ValueError as exc:
            raise ValueError("task_id must be a valid UUID") from exc

    def _create(self, body: Mapping[str, object]) -> HttpResponse:
        """POST /tasks：校验输入 -> 委托 Application.create_task -> 201。"""
        required = {"workstation_id", "deadline", "priority", "retry_limit"}
        # [填空 4] 计算缺失字段 = required 里有、但 body 里没有的字段。
        # 提示：集合差 required.difference(body)（或 required - body），
        # 再 sorted() 按字母序排序；缺失就抛 ValueError（会被映射成 422）
        missing = sorted(required.difference(body.keys()))
        if missing:
            raise ValueError(f"missing fields: {', '.join(missing)}")

        workstation_id = body["workstation_id"]
        if not isinstance(workstation_id, str):
            raise ValueError("workstation_id must be a string")

        # [填空 5] priority 枚举转换：Priority(body["priority"])
        # 注意：非法值会抛 ValueError，正好被 handle 映射成 422
        try:
          priority = Priority(body["priority"])
        except ValueError as exc:
                raise ValueError("priority must be low, normal, high, or critical") from exc

        retry_limit = body["retry_limit"]
        # [填空 6] 三个实测铁证之一：isinstance(True, int) 为真！
        # 必须先拒绝 bool（isinstance(x, bool)），再要求是 int
        if isinstance(retry_limit, bool) or not isinstance(retry_limit, int):
            raise ValueError("retry_limit must be an integer")
        retry_limit = int(retry_limit)

        raw_task_id = body.get("task_id")
        # [填空 7] 可选字段 task_id：有值就转 UUID（self._uuid(str(raw_task_id))），
        # 没有（None 或空）就给 None，让领域层自己生成
        if raw_task_id is None or str(raw_task_id).strip() == "":
            task_id = None
        else:
            task_id = self._uuid(str(raw_task_id).strip())



        task = self._application.create_task(
            workstation_id=workstation_id,
            deadline=_parse_aware_datetime(body["deadline"], "deadline"),
            created_at=self._clock(),
            retry_limit=retry_limit,
            task_id=task_id,
            priority=priority,
        )
        return HttpResponse(201, {"task": task_to_dict(task)})

    def _dispatch(self, request: HttpRequest) -> HttpResponse:
        """路由表：method + path -> 具体处理；未命中返回 ROUTE_NOT_FOUND。"""
        method = request.method.upper()
        segments = self._segments(request.path)

        # [填空 8] 健康检查：method == "GET" 且 segments == ["health", "live"]
        if method == "GET" and segments == ["health", "live"]:
            return HttpResponse(200, {"status": "ok"})

        # [填空 9] 创建任务：method == "POST" 且 segments == ["tasks"]
        if method == "POST" and segments == ["tasks"]:
            return self._create(request.body)

        if len(segments) >= 2 and segments[0] == "tasks":
            task_id = self._uuid(segments[1])
            if method == "GET" and len(segments) == 2:
                task = self._application.get(task_id)
                return HttpResponse(200, {"task": task_to_dict(task)})
            # [填空 10] 取消：POST + ["tasks", id, "cancel"]，
            # 委托 cancel_task(task_id, self._clock())，返回 (task, event)
            if method == "POST" and len(segments) == 3 and segments[2] == "cancel":
                task, event = self._application.cancel_task(
                    task_id, self._clock()
                )
                return HttpResponse(
                    200,
                    {
                        "task": task_to_dict(task),
                        "event": event_to_dict(event),
                    },
                )
            # [填空 11] 事件列表：GET + ["tasks", id, "events"]，
            # 委托 list_events(task_id)，序列化成 [EventDict]
            if method == "GET" and len(segments) == 3 and segments[2] == "events":
                events = self._application.list_events(task_id)
                return HttpResponse(
                    200,
                    {"events": [event_to_dict(event) for event in events]},
                )
        # [填空 12] 所有未命中的路由 -> 404 ROUTE_NOT_FOUND
        return  _error(404, "ROUTE_NOT_FOUND", "route not found")



    def handle(self, request: HttpRequest) -> HttpResponse:
        """统一异常翻译：把领域异常映射成固定错误结构（500 必须脱敏）。"""
        try:
            return self._dispatch(request)
        except (ValueError, TypeError):
            return _error(422, "INVALID_INPUT", "request validation failed")
        except TaskNotFound:
            return _error(404, "TASK_NOT_FOUND", "task not found")
        except (DuplicateTask, TaskConflict):
            return _error(409, "TASK_CONFLICT", "task conflict")
        except RepositoryFailure:
            return _error(503, "SERVICE_UNAVAILABLE", "service unavailable")
        except Exception:
            # 500 脱敏：不把原始异常（可能含密码/连接串）写进响应
            return _error(500, "INTERNAL_ERROR", "internal server error")
