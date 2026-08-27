from __future__ import annotations

import json
from math import inf, nan
from pathlib import Path
import sys

sys.path.insert(0, str(Path.cwd()))

from tests.test_vision import valid_payload
from w08_agent.ros_bridge import FakeRosActionAdapter, RosActionGateway
from w08_agent.tools import Principal, build_public_tool_registry
from w08_agent.vision import VisionContractError, parse_inspection_result


principal = Principal(
    "supervisor-1", "supervisor", True, "trusted_auth_context"
)
registry = build_public_tool_registry({"navigate_to": lambda args: dict(args)})
registry.invoke(
    tool_name="navigate_to",
    arguments={"workstation_id": "station_A"},
    principal=principal,
    idempotency_key="K",
    approval_granted=True,
)
tool_replay = registry.invoke(
    tool_name="navigate_to",
    arguments={"workstation_id": "station_B"},
    principal=principal,
    idempotency_key="K",
    approval_granted=True,
)
print(
    "TOOL_DIFF_ARGS_ACCEPTED",
    tool_replay.replayed_from_idempotency_cache,
    tool_replay.value,
)

adapter = FakeRosActionAdapter()
gateway = RosActionGateway(adapter)
first = gateway.dispatch(
    mission_id="M1",
    workstation_id="station_A",
    device_state="READY",
    timeout_s=1,
    idempotency_key="K",
)
second = gateway.dispatch(
    mission_id="M2",
    workstation_id="station_B",
    device_state="READY",
    timeout_s=1,
    idempotency_key="K",
)
print(
    "GATEWAY_DIFF_FINGERPRINT_ACCEPTED",
    second == first,
    adapter.execute_count,
    adapter.last_goal.mission_id,
    adapter.last_goal.workstation_id,
)

naive = parse_inspection_result(
    json.dumps(valid_payload(captured_at="2026-07-25T08:03:00"))
)
print("NAIVE_CAPTURED_AT_ACCEPTED", naive.captured_at.tzinfo is None)

for name, value in (("BOOL", True), ("NAN", nan), ("INF", inf)):
    try:
        parse_inspection_result(json.dumps(valid_payload(confidence=value)))
    except VisionContractError as exc:
        print(name, "REJECTED", str(exc))
    else:
        print(name, "ACCEPTED")
