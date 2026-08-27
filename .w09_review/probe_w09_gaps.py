from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timezone
import json
from pathlib import Path
import sys


REFERENCE = Path(
    "/mnt/c/Users/Administrator/.codex/visualizations/2026/08/10/"
    "019fea36-8d46-7153-a742-904d87b73cd1/w09_inputs/"
    "W09_参考代码_静态与Fallback已验证"
)
sys.path.insert(0, str(REFERENCE))

from contracts import ApprovalRecord, InspectionResult, MissionEnvelope
from contracts import validate_approval, validate_inspection
from pipeline import AdapterReply, AdapterStatus, FakeRos2ActionAdapter
from pipeline import MissionOrchestrator, RetryPolicy


NOW = datetime(2026, 9, 25, 9, 0, tzinfo=timezone.utc)


def clock() -> datetime:
    return NOW


def mission() -> MissionEnvelope:
    return MissionEnvelope(
        schema_version="1.0",
        mission_id="mission-probe",
        request_id="request-probe",
        actor_id="operator-probe",
        actor_role="operator",
        intent="inspect_workstation",
        workstation_id="station_A",
        reason="probe",
        created_at="2026-09-25T08:55:00+00:00",
        expires_at="2026-09-25T09:30:00+00:00",
        approval_id="approval-probe",
    )


def approval() -> ApprovalRecord:
    return ApprovalRecord(
        approval_id="approval-probe",
        mission_id="mission-probe",
        approver_id="supervisor-probe",
        approver_role="supervisor",
        decision="APPROVED",
        scope=("intent:inspect_workstation", "workstation:station_A"),
        issued_at="2026-09-25T08:58:00+00:00",
        expires_at="2026-09-25T09:15:00+00:00",
    )


def inspection(confidence: object) -> InspectionResult:
    return InspectionResult(
        schema_version="1.0",
        observation_id="observation-probe",
        mission_id="mission-probe",
        station_id="station_A",
        captured_at="2026-09-25T09:00:00+00:00",
        label="normal",
        confidence=confidence,  # type: ignore[arg-type]
        evidence_ref="evidence/probe.json",
        untrusted_text_detected=False,
        model_source="deterministic-fallback",
    )


def run() -> dict[str, object]:
    base_mission = mission()
    base_approval = approval()

    future_issued_errors = validate_approval(
        replace(base_approval, issued_at="2026-09-25T09:10:00+00:00"),
        base_mission,
        now=NOW,
    )
    empty_approver_errors = validate_approval(
        replace(base_approval, approver_id=""),
        base_mission,
        now=NOW,
    )
    extra_scope_errors = validate_approval(
        replace(base_approval, scope=base_approval.scope + ("tool:write_plc",)),
        base_mission,
        now=NOW,
    )
    bool_confidence_errors = validate_inspection(
        inspection(True),
        base_mission,
    )

    negated_adapter = FakeRos2ActionAdapter(
        [AdapterReply(AdapterStatus.SUCCEEDED, 1.0, "NAV_OK")]
    )
    negated_orchestrator = MissionOrchestrator(
        known_workstations={"station_A"},
        adapter=negated_adapter,
        clock=clock,
    )
    negated = negated_orchestrator.run(
        natural_language="Do not inspect station_A",
        mission=base_mission,
        approval=base_approval,
    )

    boundary_adapter = FakeRos2ActionAdapter(
        [
            AdapterReply(AdapterStatus.TRANSIENT_FAILURE, 90.0, "LINK_GLITCH"),
            AdapterReply(AdapterStatus.SUCCEEDED, 0.0, "NAV_OK"),
        ]
    )
    boundary_orchestrator = MissionOrchestrator(
        known_workstations={"station_A"},
        adapter=boundary_adapter,
        clock=clock,
        retry_policy=RetryPolicy(max_attempts=3, total_timeout_s=90.0),
    )
    boundary = boundary_orchestrator.run(
        natural_language="Inspect station_A",
        mission=base_mission,
        approval=base_approval,
    )

    return {
        "future_issued_approval_accepted": future_issued_errors == [],
        "empty_approver_id_accepted": empty_approver_errors == [],
        "extra_scope_accepted": extra_scope_errors == [],
        "bool_confidence_accepted": bool_confidence_errors == [],
        "negated_instruction_result": negated.result_code,
        "negated_instruction_dispatch_count": negated_adapter.dispatch_count,
        "exact_timeout_boundary_result": boundary.result_code,
        "exact_timeout_boundary_state": boundary.state.value,
        "exact_timeout_boundary_dispatch_count": boundary_adapter.dispatch_count,
        "exact_timeout_boundary_calls": boundary_adapter.calls,
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, sort_keys=True))
