from __future__ import annotations

import json
from datetime import datetime, timezone

from w08_agent.ros_bridge import FakeRosActionAdapter, RosActionGateway
from w08_agent.tools import Principal, build_public_tool_registry
from w08_agent.vision import VisionContractError, parse_inspection_result


principal = Principal("supervisor-1", "supervisor", True, "trusted_auth_context")


def probe_registry_conflict() -> None:
    registry = build_public_tool_registry()
    first = registry.invoke(
        tool_name="navigate_to",
        arguments={"workstation_id": "station_A"},
        principal=principal,
        idempotency_key="same-key",
        approval_granted=True,
    )
    second = registry.invoke(
        tool_name="navigate_to",
        arguments={"workstation_id": "station_B"},
        principal=principal,
        idempotency_key="same-key",
        approval_granted=True,
    )
    print("registry_same_key_different_args_rejected=False")
    print(f"registry_second_replayed={second.replayed_from_idempotency_cache}")
    print(f"registry_first_equals_second={first.value == second.value}")


def probe_gateway_conflict() -> None:
    adapter = FakeRosActionAdapter()
    gateway = RosActionGateway(adapter)
    first = gateway.dispatch(
        mission_id="MIS-1",
        workstation_id="station_A",
        device_state="READY",
        timeout_s=1.0,
        idempotency_key="same-key",
    )
    second = gateway.dispatch(
        mission_id="MIS-2",
        workstation_id="station_B",
        device_state="READY",
        timeout_s=1.0,
        idempotency_key="same-key",
    )
    print("gateway_same_key_different_request_rejected=False")
    print(f"gateway_execute_count={adapter.execute_count}")
    print(f"gateway_first_equals_second={first == second}")


def vision_payload(captured_at: str, confidence: object) -> str:
    return json.dumps(
        {
            "schema_version": "1.0",
            "observation_id": "OBS-1",
            "mission_id": "MIS-1",
            "station_id": "station_A",
            "captured_at": captured_at,
            "label": "UNCERTAIN",
            "confidence": confidence,
            "evidence_ref": "sha256:x",
            "untrusted_text_detected": False,
            "model_source": "probe",
        }
    )


def probe_vision_edges() -> None:
    naive = parse_inspection_result(vision_payload("2026-08-10T10:00:00", 0.5))
    print(f"vision_naive_timestamp_rejected=False tzinfo={naive.captured_at.tzinfo}")
    for label, value in (("nan", float("nan")), ("inf", float("inf")), ("bool", True)):
        try:
            parse_inspection_result(vision_payload("2026-08-10T10:00:00+00:00", value))
        except VisionContractError:
            print(f"vision_{label}_rejected=True")
        else:
            print(f"vision_{label}_rejected=False")


if __name__ == "__main__":
    print(f"probe_time={datetime.now(timezone.utc).isoformat()}")
    probe_registry_conflict()
    probe_gateway_conflict()
    probe_vision_edges()
