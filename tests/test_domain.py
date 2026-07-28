# tests/test_domain.py
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import unittest
from uuid import UUID

from industrial_task_service.domain import (
    InspectionTask,
    Priority,
    TaskStatus,
    event_to_dict,
    parse_inspection_task,
    task_to_dict,
)

FIXED_NOW = datetime.fromisoformat("2026-07-28T09:00:00+00:00")
FIXED_PAYLOAD: dict[str, object] = {
    "task_id": "00000000-0000-0000-0000-000000000101",
    "workstation_id": " ST-07 ",
    "deadline": "2026-07-28T10:30:00+00:00",
    "priority": "high",
    "retry_limit": 2,
}

class TestInspectionTask(unittest.TestCase):
    def test_fixed_payload_and_serialization(self) -> None:
        payload = deepcopy(FIXED_PAYLOAD)
        task = parse_inspection_task(payload, FIXED_NOW)
        self.assertEqual(payload, FIXED_PAYLOAD)
        self.assertEqual(
            task_to_dict(task),
            {
                "task_id": "00000000-0000-0000-0000-000000000101",
                "workstation_id": "ST-07",
                "deadline": "2026-07-28T10:30:00+00:00",
                "priority": "high",
                "retry_limit": 2,
                "created_at": "2026-07-28T09:00:00+00:00",
                "status": "pending",
            },
        )

    def test_default_task_ids_are_unique(self) -> None:
        deadline = FIXED_NOW + timedelta(hours=1)
        first = InspectionTask("ST-01", deadline, FIXED_NOW)
        second = InspectionTask("ST-01", deadline, FIXED_NOW)
        self.assertNotEqual(first.task_id, second.task_id)

    def test_retry_boundaries_zero_and_three(self) -> None:
        for retry in (0, 3):
            with self.subTest(retry=retry):
                payload = deepcopy(FIXED_PAYLOAD)
                payload["retry_limit"] = retry
                self.assertEqual(
                    parse_inspection_task(payload, FIXED_NOW).retry_limit,
                    retry,
                )

    def test_blank_and_missing_workstation_are_rejected(self) -> None:
        blank = deepcopy(FIXED_PAYLOAD)
        blank["workstation_id"] = "   "
        with self.assertRaisesRegex(ValueError, "workstation_id"):
            parse_inspection_task(blank, FIXED_NOW)
        missing = deepcopy(FIXED_PAYLOAD)
        del missing["workstation_id"]
        with self.assertRaisesRegex(ValueError, "missing fields"):
            parse_inspection_task(missing, FIXED_NOW)

    def test_invalid_retry_and_priority_are_rejected(self) -> None:
        for bad_retry in (True, -1, 4):
            with self.subTest(retry=bad_retry):
                payload = deepcopy(FIXED_PAYLOAD)
                payload["retry_limit"] = bad_retry
                with self.assertRaisesRegex(ValueError, "retry_limit"):
                    parse_inspection_task(payload, FIXED_NOW)
        bad_priority = deepcopy(FIXED_PAYLOAD)
        bad_priority["priority"] = "urgent"
        with self.assertRaisesRegex(ValueError, "priority"):
            parse_inspection_task(bad_priority, FIXED_NOW)

    def test_naive_and_non_future_deadlines_are_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "created_at.*timezone-aware"):
            parse_inspection_task(FIXED_PAYLOAD, datetime(2026, 7, 28, 9, 0))
        payload = deepcopy(FIXED_PAYLOAD)
        payload["deadline"] = FIXED_NOW.isoformat()
        with self.assertRaisesRegex(ValueError, "deadline.*after"):
            parse_inspection_task(payload, FIXED_NOW)

    def test_legal_transition_creates_event(self) -> None:
        task = parse_inspection_task(FIXED_PAYLOAD, FIXED_NOW)
        occurred_at = FIXED_NOW + timedelta(minutes=5)
        updated, event = task.transition_to(TaskStatus.APPROVED, occurred_at)
        self.assertIs(task.status, TaskStatus.PENDING)
        self.assertIs(updated.status, TaskStatus.APPROVED)
        self.assertEqual(event.task_id, task.task_id)
        self.assertEqual(event.from_status, TaskStatus.PENDING)
        self.assertEqual(event.to_status, TaskStatus.APPROVED)
        self.assertEqual(
            event_to_dict(event)["occurred_at"],
            "2026-07-28T09:05:00+00:00",
        )
        UUID(event_to_dict(event)["event_id"])

    def test_terminal_state_cannot_restart(self) -> None:
        task = parse_inspection_task(FIXED_PAYLOAD, FIXED_NOW)
        approved, _ = task.transition_to(
            TaskStatus.APPROVED, FIXED_NOW + timedelta(minutes=1)
        )
        running, _ = approved.transition_to(
            TaskStatus.RUNNING, FIXED_NOW + timedelta(minutes=2)
        )
        completed, _ = running.transition_to(
            TaskStatus.COMPLETED, FIXED_NOW + timedelta(minutes=3)
        )
        with self.assertRaisesRegex(ValueError, "illegal transition"):
            completed.transition_to(
                TaskStatus.RUNNING, FIXED_NOW + timedelta(minutes=4)
            )

if __name__ == "__main__":
    unittest.main()