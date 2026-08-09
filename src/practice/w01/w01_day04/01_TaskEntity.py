import unittest
# record Task(UUID id, TaskStatus status) {}

# @Entity
# class TaskEntity {
#     @Id String taskId;
#     String status;
# }


from dataclasses import dataclass


@dataclass(frozen=True)
class Task:
    task_id: str
    status: str

@dataclass
class TaskRecord:
    task_id: str
    status_code: str



task = Task("T-1", "PENDING")
print(task.status)

def to_record(task: Task) -> TaskRecord:
    return TaskRecord(task.task_id, task.status)


print(to_record(Task("T-2", "APPROVED")))


def to_domain(row: TaskRecord) -> Task:
    if row.status_code not in {"PENDING", "APPROVED"}:
        raise ValueError("unknown persisted status")
    return Task(row.task_id, row.status_code)

class MappingTest(unittest.TestCase):
    def test_valid_row_maps_to_domain(self) -> None:
        self.assertEqual(
            to_domain(TaskRecord("T-3", "APPROVED")),
            Task("T-3", "APPROVED"),
        )

    def test_corrupt_row_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "unknown"):
            to_domain(TaskRecord("T-3", "BROKEN"))


if __name__ == "__main__":
    unittest.main(verbosity=2)