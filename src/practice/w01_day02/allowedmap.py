import unittest
from datetime import datetime,timedelta


from dataclasses import dataclass, replace, field
from enum import Enum
from uuid import UUID, uuid4

from hamcrest import raises

class TaskStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
class Status(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    COMPLETED = "completed"

# `dict[Status, frozenset[Status]]`：源状态到允许目标集合。
ALLOWED = {Status.PENDING: frozenset({Status.APPROVED})}

# `.get(self.status, frozenset())`：终态/未知源默认无边。
print(ALLOWED.get(Status.PENDING))
print(ALLOWED.get(Status.PENDING,frozenset()))
print(Status.PENDING in ALLOWED.get(Status.PENDING,frozenset()))
print(ALLOWED.get(Status.COMPLETED))
# 终态查不到键时得到空集合，所以不会意外放行。
print(ALLOWED.get(Status.COMPLETED,frozenset()))



print("======middle=====")

class Status2(str, Enum):
    PENDING = "pending"
    RUNNING = "running"

@dataclass(frozen=True)
class Task:
    status:Status2 = Status2.PENDING

    def transition_to(self,target:Status2) ->"Task":
        if self.status  is not Status.PENDING or target is not Status.RUNNING:
           raise ValueError("illegal transition")
        return replace(self,status=target)

old = Task()
new = old.transition_to(Status.RUNNING)
print(old.status.value, new.status.value)


print("======difficult=====")

@dataclass(frozen=True)
class Event:
    task_id: UUID
    before: Status
    after: Status
    occurred_at: datetime
    event_id: UUID = field(default_factory=uuid4)


@dataclass(frozen=True)
class Task:
    created_at: datetime
    task_id: UUID = field(default_factory=uuid4)
    status: Status = Status.PENDING



    def transition_to(self,target:Status, at: datetime) ->tuple["Task", Event]:
       # if target not in ALLOWED:
       if target  not in ALLOWED.get(self.status,frozenset()):
           raise ValueError(f"illegal transition: {self.status.value} -> {target.value}")

       if at.tzinfo is None or at.tzinfo.utcoffset() is None or at<self.created_at:
           raise ValueError("illegal transition")
       updated = replace(self, status=target)
       return updated,  Event(self.task_id,self.status,target,at)


class TransitionTest(unittest.TestCase):
    def test_transition_keeps_original_and_creates_event(self) -> None:
        now = datetime.fromisoformat("2026-07-28T09:00:00+00:00")
        task = Task(now)
        updated, event = task.transition_to(Status.APPROVED, now + timedelta(minutes=1))
        self.assertIs(task.status, Status.PENDING)
        self.assertIs(updated.status, Status.APPROVED)
        self.assertEqual((event.before, event.after), (Status.PENDING, Status.APPROVED))

    def test_terminal_has_no_outgoing_edge(self) -> None:
        now = datetime.fromisoformat("2026-07-28T09:00:00+00:00")
        with self.assertRaisesRegex(ValueError, "illegal transition"):
            Task(now, status=Status.COMPLETED).transition_to(Status.APPROVED, now)


if __name__ == "__main__":
    unittest.main()