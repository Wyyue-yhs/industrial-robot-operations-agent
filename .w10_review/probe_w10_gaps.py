from __future__ import annotations

import json
import sys
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

REF = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(REF))

from tests.helpers import NOW, iso_at, make_status
from w10_mvp.claims import validate_portfolio_claim
from w10_mvp.contracts import SUPPORTED_SCHEMA_VERSION, ReplayMissionEnvelope
from w10_mvp.edge import EdgeEvent, StoreAndForwardQueue
from w10_mvp.gate import Phase4Evidence, evaluate_phase4
from w10_mvp.replay import MissionEvent, replay
from w10_mvp.twin import TwinStateStore
from w10_mvp.vlm import guard_vlm_response


def mission_event(sequence: int, event_type: str, **payload: object) -> MissionEvent:
    return MissionEvent(
        schema_version=SUPPORTED_SCHEMA_VERSION,
        event_id=f"evt-{sequence}",
        mission_id="mission-1",
        request_id="request-1",
        station_id="station-A",
        sequence=sequence,
        event_type=event_type,
        payload=payload,
    )


def main() -> None:
    results: dict[str, object] = {}

    float_sequence = replace(make_status(), sequence=1.5)
    try:
        float_sequence.validate()
        results["workstation_float_sequence_accepted"] = True
    except Exception as exc:
        results["workstation_float_sequence_accepted"] = type(exc).__name__

    twin = TwinStateStore()
    twin.set_simulation_available("false")
    results["string_false_keeps_simulation_available"] = twin.apply(
        make_status(), now=NOW
    ).applied

    events = (
        mission_event(1, "APPROVAL_GRANTED"),
        mission_event(2, "MISSION_CREATED"),
        mission_event(3, "INSPECTION_RECORDED", label="SAFE_TO_RESUME"),
        mission_event(4, "NAVIGATION_FINISHED", terminal="SUCCEEDED"),
    )
    replay_result = replay(events, {})
    results["invalid_event_order_accepted"] = replay_result.accepted
    results["unsafe_inspection_label_projected"] = replay_result.final_state.get(
        "inspection_label"
    )

    edge = StoreAndForwardQueue()
    bool_event = EdgeEvent("edge-bool", True, "TELEMETRY", iso_at(), {})
    results["edge_bool_sequence_accepted"] = edge.offer(bool_event).accepted
    future = StoreAndForwardQueue()
    future.offer(EdgeEvent("future", 1, "TELEMETRY", iso_at(60), {}))
    future_result = future.recover(network_available=True, now=NOW)
    results["future_telemetry_forwarded"] = future_result.forwarded_ids

    raw = json.dumps({"label": "NORMAL", "confidence": 0.99})
    guarded = guard_vlm_response(
        raw,
        observation_id="obs-1",
        mission_id="mission-1",
        station_id="station-A",
        captured_at=iso_at(0.2),
        evidence_ref="fixture://normal-01",
        model_source="mock-vlm",
        device_state=make_status(),
    )
    results["vlm_missing_evidence_accepted"] = guarded.reason

    threshold = guard_vlm_response(
        json.dumps({
            "label": "NORMAL",
            "confidence": 0.01,
            "evidence": [],
            "requested_action": "NONE",
        }),
        observation_id="obs-2",
        mission_id="mission-1",
        station_id="station-A",
        captured_at=iso_at(0.2),
        evidence_ref="fixture://normal-01",
        model_source="mock-vlm",
        device_state=make_status(),
        minimum_confidence=-1.0,
    )
    results["negative_threshold_accepts_low_confidence"] = threshold.reason

    claim = validate_portfolio_claim(
        "Deployed on Siemens Industrial Edge.",
        has_product_runtime_evidence="false",
    )
    results["string_false_runtime_evidence_bypasses_claim_gate"] = claim.accepted

    evidence = Phase4Evidence(
        fallback_tests_passed="yes",
        replay_diff_passed="yes",
        disconnect_recovery_passed="yes",
        stale_state_rejected="yes",
        vlm_manifest_cases=24,
        vlm_failure_modes_passed="yes",
        unsafe_path_count=0,
        scope_docs_complete="yes",
        siemens_product_runtime_verified="yes",
        external_application_verified="yes",
    )
    gate = evaluate_phase4(evidence)
    results["truthy_strings_pass_external_gate"] = gate.external_gate

    print(json.dumps(results, indent=2, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
