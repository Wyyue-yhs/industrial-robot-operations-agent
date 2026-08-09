import unittest
from dataclasses import dataclass
from uuid import UUID

raw = "12345678-1234-5678-1234-567812345678"
value = UUID(raw)
print(str(value))

from datetime import datetime, timezone
from enum import Enum


class TaskStatus(Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"

@dataclass(frozen=True)
class Task:
    task_id: UUID
    status: TaskStatus
    created_at: datetime

@dataclass
class TaskRecord:
    task_id: str
    status: str
    created_at: datetime


def normalize_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        raise ValueError("naive datetime is forbidden")
    return value.astimezone(timezone.utc)


moment = datetime(2026, 7, 30, 10, 0, tzinfo=timezone.utc)
print(TaskStatus("APPROVED").value, normalize_utc(moment).isoformat())


def to_domain(row: TaskRecord) -> Task:
    if row.created_at.tzinfo is None:
        raise ValueError("persisted datetime must be aware")
    return Task(
        UUID(row.task_id),
        TaskStatus(row.status),
        row.created_at.astimezone(timezone.utc),
    )


class MapperTest(unittest.TestCase):
    def test_round_trip_types(self) -> None:
        row = TaskRecord(
            "12345678-1234-5678-1234-567812345678",
            "PENDING",
            datetime(2026, 7, 30, tzinfo=timezone.utc),
        )
        task = to_domain(row)
        self.assertIsInstance(task.task_id, UUID)
        self.assertIs(task.status, TaskStatus.PENDING)

    def test_naive_time_is_rejected(self) -> None:
        row = TaskRecord(
            "12345678-1234-5678-1234-567812345678",
            "PENDING",
            datetime(2026, 7, 30),
        )
        with self.assertRaisesRegex(ValueError, "aware"):
            to_domain(row)


if __name__ == "__main__":
    unittest.main(verbosity=2)


