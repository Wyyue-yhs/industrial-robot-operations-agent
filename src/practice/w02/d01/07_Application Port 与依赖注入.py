from dataclasses import dataclass


class ApplicationPort(Protocol):
    def create_task(self, command: dict[str, object]) -> dict[str, object]: ...
    def get_task(self, task_id: UUID) -> dict[str, object]: ...
    def cancel_task(
        self, task_id: UUID
    ) -> tuple[dict[str, object], dict[str, object]]: ...
    def list_events(self, task_id: UUID) -> tuple[dict[str, object], ...]: ...




@dataclass(frozen=True)
class HttpAdapter:
    application: ApplicationPort

    def health_live(self) -> HttpResponse:
        return HttpResponse(200, {"status": "ok"})

# `def create_adapter(application_factory: object) -> HttpAdapter:`：
# **组合根工厂**。参数是 `application_factory`（一个返回 Application 的可调用对象）而不是实例——为什么？
# **延迟创建**：需要时才造，装配逻辑集中。
def create_adapter(application_factory: object) -> HttpAdapter:
    # 创建实现。
    application = application_factory()
    required = ("create_task", "get_task", "cancel_task", "list_events")
    #：**运行时检查每个方法**。
    # `getattr(obj, name, None)` 拿不到就 None，`callable(...)` 确认可调用。
    # 为什么运行时还要查？Protocol 是**静态检查工具**（IDE/mypy），
    # 运行时不强制；**组合根快速失败**让"缺方法"在启动时暴露，而不是等请求进来才崩（Java 对照：Spring 启动时 Bean 装配失败立刻抛异常）。
    missing = [name for name in required if not callable(getattr(application, name, None))]
    if missing:
        raise TypeError(f"application port missing: {missing}")
    return HttpAdapter(application)