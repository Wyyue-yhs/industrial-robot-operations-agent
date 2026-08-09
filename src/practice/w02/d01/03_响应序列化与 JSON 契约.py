
from datetime import UTC, datetime
from enum import Enum
from uuid import UUID


class Status(Enum):
    PENDING = "pending"


def utc_text(value: datetime) -> str:
    return value.astimezone(UTC).isoformat().replace("+00:00", "Z")


def task_to_dict(task: object) -> dict[str, object]:
    return {
        "task_id": str(task.task_id),
        "workstation_id": task.workstation_id,
        "status": task.status.value,
        "created_at": utc_text(task.created_at),
        "deadline": utc_text(task.deadline),
    }

# difficult
import json


def assert_json_contract(value: dict[str, object]) -> str:
    encoded = json.dumps(
        value,
        # `ensure_ascii=False`：**不把非 ASCII 转成 `\uXXXX`**。
        # 为什么？中文直接输出可读（Java 对照：Jackson 默认也保留 UTF-8 原文）
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        # `allow_nan=False`：**拒绝 NaN/Infinity**。为什么？
        # 严格 JSON 标准里没有 NaN——`json.dumps(float("nan"))` 默认会输出 `NaN`（非法 JSON），`allow_nan=False` 让它抛 `ValueError`。**实测已确认**。
        allow_nan=False,
    )
    # `decoded = json.loads(encoded)`：**解码回来**。
    decoded = json.loads(encoded)
    if decoded != value:
        raise AssertionError("round-trip changed response")
    return encoded


