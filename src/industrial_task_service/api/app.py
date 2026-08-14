# src/industrial_task_service/api/app.py
"""FastAPI 薄封装：只做协议适配，不写业务。

职责边界：
- FastAPI 负责：接住真实 HTTP、依赖注入、把 Adapter 响应转成 JSONResponse
- TaskHttpAdapter 负责：解释 HTTP 语义（解析/校验/错误映射）
- W01 Application 负责：执行业务动作（创建/查询/取消/事件）
本文件【禁止】出现：任务状态转换、Repository 调用、数据库 Session。
"""
from fastapi import FastAPI


from industrial_task_service.http_adapter import TaskHttpAdapter
from industrial_task_service.health import HealthService
from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
# import json
# from datetime import datetime, timezone
# from uuid import uuid4, UUID
#
from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
#
#
from industrial_task_service.http_adapter import (
    HttpRequest,
    HttpResponse,
    TaskHttpAdapter,
)
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, StrictInt
#
# from industrial_task_service.application import (
#      TaskService,# 导入 W01 Application 的具体类名（application.py 里找）
#
# )
# from industrial_task_service.file_repository import (
#     JsonStateRepository  # 导入具体 Repository（file_repository.py 里找）
# )
# from industrial_task_service.repository import InMemoryTaskRepository
#
#
# # ---------- 组合根：装配 Adapter（依赖注入的"接线处"）----------
# def _build_adapter() -> TaskHttpAdapter:
#     # [填空 C] 创建真实 Repository（W01 的 file_repository）
#     # JsonStateRepository.__init__(self, path: Path)
#     repository = InMemoryTaskRepository()
#     # [填空 D] 创建 W01 Application，把 repository 注入进去
#     application = TaskService(repository)
#     # [填空 E] 创建 Adapter，注入 application + clock（用 UTC 真实时钟）
#     adapter = TaskHttpAdapter(application,lambda: datetime.now(timezone.utc))
#     return adapter
#
#
# # 模块级：启动时装配一次（单例）
# adapter = _build_adapter()

class CreateTaskRequest(BaseModel):
    class Config:
        extra = "forbid"

    workstation_id: str
    deadline: datetime
    priority: str
    retry_limit: StrictInt
    task_id: UUID | None = None


def _to_http_response(response: HttpResponse) -> JSONResponse:
    """把 Adapter 的 HttpResponse 翻译成 FastAPI 响应（唯一的转换点）。"""
    return JSONResponse(status_code=response.status_code, content=response.body)


def _error_response(
    status_code: int,
    code: str,
    message: str,
) -> JSONResponse:
    return _to_http_response(
        HttpResponse(
            status_code=status_code,
            body={"error": {"code": code, "message": message}},
        )
    )

def create_app(adapter: TaskHttpAdapter, health_service: HealthService) -> FastAPI:
    app = FastAPI(title="Industrial Task Service", version="0.2.0")

    # _to_http_response(...)
    # 五个 @app 路由
    # 路由直接使用参数 adapter

    @app.exception_handler(RequestValidationError)
    async def request_validation_error_handler(
            _request: Request,
            _exc: RequestValidationError,
    ) -> JSONResponse:
        return _error_response(
            422,
            "INVALID_INPUT",
            "request validation failed",
        )

    @app.exception_handler(StarletteHTTPException)
    async def route_not_found_handler(
            _request: Request,
            exc: StarletteHTTPException,
    ) -> JSONResponse:
        if exc.status_code == 404:
            return _error_response(
                404,
                "ROUTE_NOT_FOUND",
                "route not found",
            )
        return _error_response(
            exc.status_code,
            "HTTP_ERROR",
            "http error",
        )

    @app.exception_handler(Exception)
    async def unexpected_error_handler(
            _request: Request,
            _exc: Exception,
    ) -> JSONResponse:
        return _error_response(
            500,
            "INTERNAL_ERROR",
            "internal server error",
        )

    @app.get("/health/live")
    def live() -> JSONResponse:
        response = health_service.liveness()
        return JSONResponse(status_code=response.status_code, content=response.body)

    @app.get("/health/ready")
    def ready() -> JSONResponse:
        response = health_service.readiness()
        return JSONResponse(status_code=response.status_code, content=response.body)


    # ---------- 4 个业务路由：FastAPI 输入 → HttpRequest → handle → JSON ----------

    @app.post("/tasks")
    async def create_task(payload: CreateTaskRequest) -> JSONResponse:
        # [填空 1] 读取请求体 JSON（await request.json()）→ 转成 dict

        body = jsonable_encoder(payload, exclude_none=True)
        # [填空 2] 组装 HttpRequest(method="POST", path="/tasks", body=body)
        http_request =HttpRequest(method="POST", path="/tasks", body=body)
        # [填空 3] 调 adapter.handle(http_request) → 得到 HttpResponse
        response = adapter.handle(http_request)

        # [填空 4] 转成 FastAPI 响应返回
        return _to_http_response(response)


    @app.get("/tasks/{task_id}")
    async def get_task(task_id: str) -> JSONResponse:
        # [填空 5] 组装 HttpRequest("GET", f"/tasks/{task_id}") —— GET 无 body
        # [填空 6] handle + 转换返回（和填空 3/4 同样的两步）

        response = adapter.handle(HttpRequest("GET", f"/tasks/{task_id}"))
        return _to_http_response(response)


    @app.post("/tasks/{task_id}/cancel")
    async def cancel_task(task_id: str) -> JSONResponse:
        # [填空 7] 组装 HttpRequest("POST", f"/tasks/{task_id}/cancel")

        response = adapter.handle(HttpRequest("POST", f"/tasks/{task_id}/cancel"))
        # [填空 8] handle + 转换返回
        return _to_http_response(response)


    @app.get("/tasks/{task_id}/events")
    async def list_events(task_id: str) -> JSONResponse:
        # [填空 9] 组装 HttpRequest("GET", f"/tasks/{task_id}/events")
        response = adapter.handle(HttpRequest("GET", f"/tasks/{task_id}/events"))
        # [填空 10] handle + 转换返回
        return _to_http_response(response)


    return app