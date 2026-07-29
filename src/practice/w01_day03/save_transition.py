def verify_transition(
    current: str, updated: str, event_from: str, event_to: str
) -> None:
    if current != event_from or updated != event_to:
        raise ValueError("conflict")


verify_transition("pending", "approved", "pending", "approved")
print("verified")


class Conflict(Exception):
    pass


def save(current: str, updated: str, before: str, after: str) -> str:
    if current != before or updated != after:
        raise Conflict("stale or inconsistent transition")
    return updated


print(save("pending", "approved", "pending", "approved"))



import unittest
from dataclasses import dataclass
from enum import Enum


class Status(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    CANCELLED = "cancelled"


class Conflict(Exception):
    pass


@dataclass(frozen=True)
class Task:
    task_id: str
    status: Status


@dataclass(frozen=True)
class Event:
    task_id: str
    before: Status
    after: Status


class Repository:
    def __init__(self, task: Task) -> None:
        self.task = task
        self.events: list[Event] = []

    def save_transition(self, task: Task, event: Event) -> None:
        if (
            task.task_id != event.task_id
            or self.task.status is not event.before
            or task.status is not event.after
        ):
            raise Conflict("stale or inconsistent")
        self.task = task
        self.events.append(event)


class ConflictTest(unittest.TestCase):
    def test_stale_write_changes_nothing(self) -> None:
        original = Task("T-1", Status.PENDING)
        repository = Repository(original)
        approved = Task("T-1", Status.APPROVED)
        repository.save_transition(
            approved, Event("T-1", Status.PENDING, Status.APPROVED)
        )
        before_events = tuple(repository.events)
        with self.assertRaises(Conflict):
            repository.save_transition(
                Task("T-1", Status.CANCELLED),
                Event("T-1", Status.PENDING, Status.CANCELLED),
            )
        self.assertEqual(repository.task, approved)
        self.assertEqual(tuple(repository.events), before_events)


if __name__ == "__main__":
    unittest.main()
