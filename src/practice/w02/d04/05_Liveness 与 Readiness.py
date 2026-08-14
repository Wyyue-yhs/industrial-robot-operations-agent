
class ReadinessProbe(Protocol):
    def check(self) -> None: ...


@dataclass(frozen=True)
class HealthResponse:
    status: int
    body: dict[str, str]



class HealthService:
    def __init__(self, probe: ReadinessProbe) -> None:
        self.probe = probe

    def live(self) -> HealthResponse:
        return HealthResponse(200, {"status": "ok"})

    def ready(self) -> HealthResponse:
        try:
            self.probe.check()
        except Exception:
            return HealthResponse(503, {"status": "not_ready"})
        return HealthResponse(200, {"status": "ready"})



class SpyProbe:
    def __init__(self, error: Exception | None = None) -> None:
        self.calls = 0
        self.error = error

    def check(self) -> None:
        self.calls += 1
        if self.error is not None:
            raise self.error

