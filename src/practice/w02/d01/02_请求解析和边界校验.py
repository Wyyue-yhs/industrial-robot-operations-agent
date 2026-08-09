from uuid import UUID


class InvalidInput(ValueError):
    pass


def parse_task_id(raw: object) -> UUID:
    if not isinstance(raw, str):
        raise InvalidInput("task_id must be a string")
    try:
        return UUID(raw)
    except ValueError as exc:
        raise InvalidInput("task_id must be UUID") from exc

# middle
from datetime import datetime
from enum import Enum

def parse_aware_datetime(raw: object) -> datetime:
    if not isinstance(raw, str):
        raise InvalidInput("deadline must be a string")
    try:
        # `raw.replace("Z", "+00:00")`：**把 `Z` 后缀换成 `+00:00`**。为什么？
        # `datetime.fromisoformat()` 不认识 `Z`（ISO-8601 的 UTC 标记），
        # 但 HTTP 客户端常发 `2026-08-06T12:00:00Z`——手工转成它能认的格式（Python 3.11+ 的 `fromisoformat` 才原生支持 Z，3.10 及以下必须这样兼容处理）。
        value = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError as exc:
        raise InvalidInput("deadline must be ISO-8601") from exc
    # **实测得到的铁证**——`fromisoformat("2026-08-06T12:00:00")` 能成功解析出 naive datetime（无时区信息），所以"能解析"不代表"有时区"。
    # **必须再查 `utcoffset()`**，否则用户发的本地时间会被当成绝对时间，deadline 全算错（Java 对照：`OffsetDateTime.parse` 会强制时区，但 `LocalDateTime.parse` 不会——同样的坑）。
    if value.utcoffset() is None:
        raise InvalidInput("deadline must include timezone")
    return value


class Priority(Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"


def parse_priority(raw: object) -> Priority:
    if not isinstance(raw, str):
        raise InvalidInput("priority must be a string")
    try:
        return Priority(raw)
    except ValueError as exc:
        raise InvalidInput("priority must be low, normal, or high") from exc

# difficult
def parse_create_body(body: object) -> dict[str, object]:
    #
    if not isinstance(body, dict):
        raise InvalidInput("body must be an object")
    #
    allowed = {"workstation_id", "deadline", "priority", "retry_limit"}
    unknown = set(body) - allowed
    if unknown:
        raise InvalidInput(f"unknown fields: {sorted(unknown)}")
    station = body.get("workstation_id")
    retry_limit = body.get("retry_limit", 0)
    if not isinstance(station, str) or not station.strip():
        raise InvalidInput("workstation_id must not be blank")
    if isinstance(retry_limit, bool) or not isinstance(retry_limit, int):
        raise InvalidInput("retry_limit must be integer")
    if not 0 <= retry_limit <= 5:
        raise InvalidInput("retry_limit out of range")
    return {
        "workstation_id": station.strip(),
        "deadline": parse_aware_datetime(body.get("deadline")),
        "priority": parse_priority(body.get("priority", "normal")),
        "retry_limit": retry_limit,
    }
