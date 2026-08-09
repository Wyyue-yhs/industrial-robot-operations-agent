from dataclasses import dataclass

from industrial_task_service.errors import TaskError


class InvalidInput(Exception):
    pass


class TaskNotFound(TaskError):
    pass


def parse_int(raw: str) -> int:
    try:
        return int(raw)
    except ValueError as exc:
        raise InvalidInput("must be integer") from exc

@dataclass(frozen=True)
class HttpResponse:
    status: int
    body: dict[str, object]

def invoke_safely(action: object) -> HttpResponse:
    try:
        return action()
    except (InvalidInput, TaskNotFound, TaskConflict, RepositoryFailure) as exc:
        return map_exception(exc)
    except Exception as exc:
        return map_exception(exc)


def has_cause(exc: BaseException, expected: type[BaseException]) -> bool:
    current = exc.__cause__
    while current is not None:
        if isinstance(current, expected):
            return True
        #`current = exc.__cause__`：从 `__cause__` 开始（Python 3 里 `raise X from Y` 设置的是 `__cause__`；`raise X`（在 except 块内）设置 `__context__`，本函数只查显式 cause）。
        current = current.__cause__
    return False