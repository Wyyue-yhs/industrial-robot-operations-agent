
def status_to_wire(status: object) -> str:
    return str(status)


import json
from datetime import datetime, timezone
from uuid import UUID


payload = {
    "task_id": str(UUID("00000000-0000-0000-0000-000000000101")),
    "created_at": datetime(2026, 7, 28, 9, tzinfo=timezone.utc).isoformat(),
}
print(json.dumps(payload, sort_keys=True))


from dataclasses import dataclass
from enum import Enum


class Priority(str, Enum):
    HIGH = "high"


@dataclass(frozen=True)
class Job:
    job_id: str
    priority: Priority
    internal_note: str

def job_to_dict(job: Job) ->  dict[str, str]:
    return {"job_id": job.job_id, "priority": job.priority.value}

import json
import unittest
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from uuid import UUID


class Status(str, Enum):
    PENDING = "pending"


@dataclass(frozen=True)
class Task:
    task_id: UUID
    created_at: datetime
    status: Status


def task_to_dict(task: Task) -> dict[str, str]:
    return {"task_id": str(task.task_id),
            "created_at": task.created_at.astimezone(timezone.utc).isoformat()
        , "status": task.status.value}

class SerializationTest(unittest.TestCase):
    def test_exact_contract_and_json(self) -> None:
        task = Task(
            UUID("00000000-0000-0000-0000-000000000101"),
            datetime.fromisoformat("2026-07-28T17:00:00+08:00"),
            Status.PENDING,
        )
        actual = task_to_dict(task)
        self.assertEqual(
            actual,
            {
                "task_id": "00000000-0000-0000-0000-000000000101",
                "created_at": "2026-07-28T09:00:00+00:00",
                "status": "pending",
            },
        )
        json.dumps(actual)


if __name__ == "__main__":
    unittest.main()