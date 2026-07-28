"""W01-D02 综合练习：机器人维护窗口领域模型。

这个文件演示了一条完整的数据处理链路：

1. 接收来自字典的外部数据；
2. 把字符串解析为 UUID、Enum 和 aware datetime；
3. 创建满足业务规则的不可变领域对象；
4. 按白名单执行状态转换并记录事件；
5. 把领域对象序列化为可交给 JSON 的普通字典。

文件末尾的测试用于验证以上契约，而不是生产代码的一部分。
"""

import json
import unittest
from copy import deepcopy
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from enum import Enum, unique
from typing import Mapping
from uuid import UUID, uuid4


# @unique 是 enum 模块提供的类装饰器。
# Python 创建 MaintenanceLevel 类时，它会检查不同枚举成员是否意外使用了相同的值。
# 例如再写 OTHER = "routine"，程序会在导入本文件时立即抛出 ValueError。
# 它保证的是“枚举值不重复”，不负责生成 UUID，也不表示数据库唯一约束。
@unique
class MaintenanceLevel(str, Enum):
    """维护级别。

    同时继承 str 和 Enum，使成员既是受限枚举，又拥有适合外部接口的字符串值。
    领域代码使用 MaintenanceLevel.URGENT，序列化时使用其 .value，即 "urgent"。
    """

    ROUTINE = "routine"
    URGENT = "urgent"


@unique
class WindowStatus(str, Enum):
    """维护窗口的生命周期状态。

    Enum 把所有合法状态集中定义，避免业务代码到处使用容易拼错的裸字符串。
    此处的 @unique 同样用于防止不同状态成员意外拥有相同的 value。
    """

    SCHEDULED = "scheduled"
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


# 状态转换白名单：键表示当前状态，值表示允许到达的目标状态。
# frozenset 是不可变集合，适合表达“固定规则”，可避免运行时被误修改。
# COMPLETED 和 CANCELLED 没有作为键出现，因此查不到任何后续状态，它们自然成为终态。
ALLOWED_WINDOW_TRANSITIONS = {
    WindowStatus.SCHEDULED: frozenset(
        {WindowStatus.ACTIVE, WindowStatus.CANCELLED}
    ),
    WindowStatus.ACTIVE: frozenset(
        {WindowStatus.COMPLETED, WindowStatus.CANCELLED}
    ),
}


def require_aware(value: datetime, field_name: str) -> None:
    """确认一个 datetime 带有可用的时区信息。

    职责：只校验“是否为 timezone-aware”，不负责解析字符串，也不负责比较时间顺序。
    field_name 用于让错误消息准确指出 created_at、start_at 等具体字段。

    naive datetime 没有明确时区，工业系统无法可靠判断它代表哪个真实时刻，所以拒绝。
    校验成功时不需要返回数据，因此返回 None；失败时抛出 ValueError。
    """

    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field_name} must be timezone-aware")


def parse_time(raw: object, field_name: str) -> datetime:
    """把外部 ISO-8601 字符串解析为 UTC aware datetime。

    职责顺序：
    1. 拒绝非字符串输入；
    2. 使用 datetime.fromisoformat 解析格式；
    3. 把底层解析异常转换成带字段名的领域边界错误；
    4. 拒绝没有时区的时间；
    5. 统一转换为 UTC，方便后续比较和序列化。
    """

    if not isinstance(raw, str):
        raise ValueError(f"{field_name} must be ISO-8601 text")
    try:
        value = datetime.fromisoformat(raw)
    except ValueError as exc:
        raise ValueError(f"{field_name} must be valid ISO-8601") from exc
    require_aware(value, field_name)
    return value.astimezone(timezone.utc)


@dataclass(frozen=True)
class WindowEvent:
    """一次维护窗口状态变化的审计记录。

    before/after 保存变化前后的状态，occurred_at 保存事件发生时间，
    window_id 把事件关联到具体维护窗口。

    frozen=True 表示实例创建后字段不可重新赋值，使已经发生的历史记录不被随意改写。
    """

    window_id: UUID
    before: WindowStatus
    after: WindowStatus
    occurred_at: datetime
    # default_factory 传入的是函数 uuid4，而不是 uuid4() 的执行结果。
    # 因此每创建一个 WindowEvent，dataclass 都会重新调用一次 uuid4，得到不同 ID。
    event_id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        """在自动生成的 __init__ 执行后检查事件自身的不变量。

        职责：保证事件时间带时区，并保证 before 与 after 确实不同。
        """

        require_aware(self.occurred_at, "occurred_at")
        if self.before is self.after:
            raise ValueError("event statuses must differ")


@dataclass(frozen=True)
class MaintenanceWindow:
    """机器人维护窗口领域对象。

    它保存机器人、起止时间、创建时间、维护级别和当前状态，并负责维护自身业务规则。
    frozen=True 让对象采用不可变更新：状态变化时创建新对象，不直接改写原对象。

    字段顺序也有意义：没有默认值的必填字段必须位于有默认值的字段之前。
    window_id 默认由 uuid4 为每个实例单独生成；status 默认从 SCHEDULED 开始。
    """

    robot_id: str
    start_at: datetime
    end_at: datetime
    created_at: datetime
    level: MaintenanceLevel
    window_id: UUID = field(default_factory=uuid4)
    status: WindowStatus = WindowStatus.SCHEDULED

    def __post_init__(self) -> None:
        """在对象创建完成后统一执行领域不变量校验与规范化。

        职责：
        - robot_id 必须是非空字符串，并规范化为去空格的大写形式；
        - window_id、level、status 必须已经是正确的领域类型；
        - 三个时间必须带时区；
        - start_at 不早于 created_at，end_at 严格晚于 start_at。
        """

        if not isinstance(self.robot_id, str) or not self.robot_id.strip():
            raise ValueError("robot_id must be non-blank text")
        # frozen=True 禁止普通赋值；这里处于初始化校验阶段，所以使用官方允许的底层方式
        # 写入规范化结果。对象返回给调用者以后仍然不能再修改。
        object.__setattr__(self, "robot_id", self.robot_id.strip().upper())
        if not isinstance(self.window_id, UUID):
            raise ValueError("window_id must be UUID")
        if not isinstance(self.level, MaintenanceLevel):
            raise ValueError("level must be MaintenanceLevel")
        if not isinstance(self.status, WindowStatus):
            raise ValueError("status must be WindowStatus")
        for name, value in (
            ("created_at", self.created_at),
            ("start_at", self.start_at),
            ("end_at", self.end_at),
        ):
            require_aware(value, name)
        if self.start_at < self.created_at:
            raise ValueError("start_at must not be before created_at")
        if self.end_at <= self.start_at:
            raise ValueError("end_at must be after start_at")

    def transition_to(
        self, target: WindowStatus, occurred_at: datetime
    ) -> tuple["MaintenanceWindow", WindowEvent]:
        """尝试把当前维护窗口转换到 target 状态。

        输入：
        - target：希望到达的目标状态；
        - occurred_at：这次状态变化发生的 aware datetime。

        职责：
        1. 校验事件时间；
        2. 根据 ALLOWED_WINDOW_TRANSITIONS 检查转换是否合法；
        3. 创建状态已更新的新窗口；
        4. 创建记录本次变化的 WindowEvent；
        5. 返回 (new_window, event)，原窗口保持不变。
        """

        require_aware(occurred_at, "occurred_at")
        if occurred_at < self.created_at:
            raise ValueError("occurred_at must not be before created_at")
        # get 的默认空集合也覆盖终态：终态没有白名单条目，所以任何目标都不允许。
        if target not in ALLOWED_WINDOW_TRANSITIONS.get(
            self.status, frozenset()
        ):
            raise ValueError(
                f"illegal transition: {self.status.value} -> {target.value}"
            )
        # dataclasses.replace 复制当前不可变对象，只覆盖 status。
        # self.status 此时仍是旧状态，因此能准确写入事件的 before 字段。
        updated = replace(self, status=target)
        event = WindowEvent(
            self.window_id, self.status, target, occurred_at
        )
        return updated, event


def parse_maintenance_window(
    payload: Mapping[str, object], created_at: datetime
) -> MaintenanceWindow:
    """把外部 Mapping 解析成可信的 MaintenanceWindow 领域对象。

    这是系统边界的解析函数，负责：
    - 一次性报告缺失的必需字段；
    - 校验 created_at；
    - 把 UUID、维护级别和时间文本转换为领域类型；
    - 把底层异常转换为调用者易理解的 ValueError；
    - 最终交给 MaintenanceWindow.__post_init__ 执行跨字段业务校验。

    函数只读取 payload，不修改调用者传入的字典。
    外部 payload 即使包含 status，也不会在这里采用，因此新建窗口始终使用 SCHEDULED 默认值。
    """

    required = {"window_id", "robot_id", "level", "start_at", "end_at"}
    # Mapping 迭代时得到键，因此集合差集可直接找出 required 中缺少的键。
    missing = sorted(required.difference(payload))
    if missing:
        raise ValueError(f"missing fields: {', '.join(missing)}")
    require_aware(created_at, "created_at")
    raw_robot = payload["robot_id"]
    if not isinstance(raw_robot, str):
        raise ValueError("robot_id must be text")
    # UUID(...) 可能因类型或文本格式错误而失败；异常链 from exc 保留原始原因。
    try:
        window_id = UUID(payload["window_id"])
    except (ValueError, TypeError, AttributeError) as exc:
        raise ValueError("window_id must be valid UUID") from exc
    # 用枚举构造器按 value 查找成员，例如 MaintenanceLevel("urgent")。
    try:
        level = MaintenanceLevel(payload["level"])
    except (ValueError, TypeError) as exc:
        raise ValueError("level must be routine or urgent") from exc
    # 使用关键字参数可清楚对应字段；status 未传入，会采用 SCHEDULED 默认值。
    return MaintenanceWindow(
        robot_id=raw_robot,
        start_at=parse_time(payload["start_at"], "start_at"),
        end_at=parse_time(payload["end_at"], "end_at"),
        created_at=created_at.astimezone(timezone.utc),
        level=level,
        window_id=window_id,
    )


def window_to_dict(window: MaintenanceWindow) -> dict[str, str]:
    """把领域对象转换为字段固定、可被 JSON 编码的普通字典。

    职责：
    - UUID 使用 str(...)；
    - Enum 使用 .value，而不是输出 Python 枚举对象；
    - datetime 统一转为 UTC 后输出 ISO-8601 字符串；
    - 只输出契约规定的字段，不泄露内部实现。

    本函数不直接调用 json.dumps，使“领域对象转字典”和“传输层编码 JSON”
    保持为两个独立步骤。
    """

    return {
        "window_id": str(window.window_id),
        "robot_id": window.robot_id,
        "level": window.level.value,
        "start_at": window.start_at.astimezone(timezone.utc).isoformat(),
        "end_at": window.end_at.astimezone(timezone.utc).isoformat(),
        "created_at": window.created_at.astimezone(timezone.utc).isoformat(),
        "status": window.status.value,
    }


# 固定测试数据让测试可重复：每次运行都得到相同时间和相同业务 ID。
# deepcopy 测试会验证解析函数没有偷偷修改 PAYLOAD。
NOW = datetime.fromisoformat("2026-07-28T09:00:00+00:00")
PAYLOAD = {
    "window_id": "00000000-0000-0000-0000-000000000301",
    "robot_id": " r-7 ",
    "level": "urgent",
    "start_at": "2026-07-28T10:00:00+00:00",
    "end_at": "2026-07-28T11:00:00+00:00",
}


class MaintenanceWindowTest(unittest.TestCase):
    """维护窗口领域契约的自动化测试。"""

    def test_fixed_parse_and_input_unchanged(self) -> None:
        """验证固定输入可解析、输入不被修改、规范化和默认状态正确。"""

        payload = deepcopy(PAYLOAD)
        window = parse_maintenance_window(payload, NOW)
        self.assertEqual(payload, PAYLOAD)
        self.assertEqual(window.robot_id, "R-7")
        self.assertIs(window.status, WindowStatus.SCHEDULED)

    def test_exact_json_friendly_output(self) -> None:
        """验证序列化字段值正确，并且结果能够交给 json.dumps。"""

        actual = window_to_dict(parse_maintenance_window(PAYLOAD, NOW))
        self.assertEqual(actual["window_id"], PAYLOAD["window_id"])
        self.assertEqual(actual["status"], "scheduled")
        json.dumps(actual)

    def test_naive_created_at_is_rejected(self) -> None:
        """验证没有时区的创建时间会被拒绝。"""

        with self.assertRaisesRegex(ValueError, "created_at"):
            parse_maintenance_window(PAYLOAD, datetime(2026, 7, 28, 9))

    def test_invalid_robot_and_level_are_rejected(self) -> None:
        """验证错误的机器人编号类型和未知维护级别都会被拒绝。"""

        bad_robot = dict(PAYLOAD, robot_id=123)
        with self.assertRaisesRegex(ValueError, "robot_id"):
            parse_maintenance_window(bad_robot, NOW)
        bad_level = dict(PAYLOAD, level="emergency")
        with self.assertRaisesRegex(ValueError, "level"):
            parse_maintenance_window(bad_level, NOW)

    def test_transition_returns_new_window_and_event(self) -> None:
        """验证合法转换返回新窗口和事件，同时不修改原窗口。"""

        original = parse_maintenance_window(PAYLOAD, NOW)
        updated, event = original.transition_to(
            WindowStatus.ACTIVE,
            datetime.fromisoformat("2026-07-28T10:00:00+00:00"),
        )
        self.assertIs(original.status, WindowStatus.SCHEDULED)
        self.assertIs(updated.status, WindowStatus.ACTIVE)
        self.assertEqual(event.window_id, original.window_id)

    def test_terminal_state_cannot_restart(self) -> None:
        """验证 COMPLETED 是终态，不能重新转回 ACTIVE。"""

        base = parse_maintenance_window(PAYLOAD, NOW)
        active, _ = base.transition_to(
            WindowStatus.ACTIVE,
            datetime.fromisoformat("2026-07-28T10:00:00+00:00"),
        )
        completed, _ = active.transition_to(
            WindowStatus.COMPLETED,
            datetime.fromisoformat("2026-07-28T11:00:00+00:00"),
        )
        with self.assertRaisesRegex(ValueError, "illegal transition"):
            completed.transition_to(
                WindowStatus.ACTIVE,
                datetime.fromisoformat("2026-07-28T11:01:00+00:00"),
            )


# 只有直接运行本文件时才启动测试；被其他模块 import 时不会自动执行。
if __name__ == "__main__":
    unittest.main(verbosity=2)
