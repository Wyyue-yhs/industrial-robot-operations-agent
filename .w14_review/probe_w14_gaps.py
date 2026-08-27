from __future__ import annotations

import json
import sys
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT))

from phase6_reference.fleet import FakeFleetRouter
from phase6_reference.robot_adapter import FakeRobotAdapter, RobotCommand, RobotIdentity
from phase6_reference.robotics import RecruiterOutreachRecord, lint_robotics_text

NOW = datetime(2026, 7, 26, 9, 0, tzinfo=timezone.utc)


def adapter(robot_id: str) -> FakeRobotAdapter:
    return FakeRobotAdapter(RobotIdentity(
        robot_id=robot_id,
        adapter_name="w14-e1-fake",
        adapter_version="1.0.0",
        contract_version="1.0",
        capabilities=("navigate",),
    ))


def command(command_id: str, idem: str) -> RobotCommand:
    return RobotCommand(
        command_id=command_id,
        mission_id="MISSION-001",
        trace_id="TRACE-001",
        robot_id="fake-amr-01",
        capability="navigate",
        contract_version="1.0",
        idempotency_key=idem,
        requested_at=NOW.isoformat(),
        deadline_at=(NOW + timedelta(seconds=30)).isoformat(),
        payload={"goal": {"x": 1.0}},
        policy_decision_id="POLICY-001",
        approval_id=None,
    )


def main() -> None:
    results: dict[str, object] = {}

    try:
        FakeFleetRouter((adapter("fake-amr-01"), adapter("fake-amr-02")), lease_seconds=1.5)
        results["float_lease_seconds_accepted"] = True
    except Exception as exc:
        results["float_lease_seconds_accepted"] = type(exc).__name__

    a = adapter("fake-amr-01")
    original = command("CMD-001", "shared-key")
    changed = command("CMD-002", "shared-key")
    changed.payload["goal"]["x"] = 9.0
    fingerprints_differ = original.fingerprint() != changed.fingerprint()
    first = a.submit(original, now=NOW)
    second = a.submit(changed, now=NOW)
    results["same_key_changed_payload_not_rejected"] = {
        "statuses": [first.status, second.status],
        "fingerprints_differ": fingerprints_differ,
    }

    fleet = FakeFleetRouter((adapter("fake-amr-01"), adapter("fake-amr-02")))
    old = fleet.route("TASK-001", "navigate", "TRACE-001", now=NOW)
    fleet.isolate_robot(old.robot_id, now=NOW)
    new = fleet.route("TASK-001", "navigate", "TRACE-001", now=NOW)
    results["isolated_task_silently_rerouted"] = [old.robot_id, new.robot_id]

    escaped = RecruiterOutreachRecord(
        outreach_id="OUT-001",
        snapshot_id="JOB-001",
        channel="LINKEDIN",
        message_version="v1",
        status="DRAFT_REQUIRES_HUMAN",
        created_at=NOW.isoformat(),
        private_contact_ref="private/../public/contact.json",
        privacy_reviewed=False,
    )
    try:
        escaped.validate()
        results["private_path_escape_accepted"] = True
    except Exception as exc:
        results["private_path_escape_accepted"] = type(exc).__name__

    results["unicode_hyphen_production_ready_lint"] = list(
        lint_robotics_text("production‑ready robot", evidence_level="E1")
    )
    results["unicode_hyphen_software_estop_lint"] = list(
        lint_robotics_text("software e‑stop restored production", evidence_level="E1")
    )

    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
