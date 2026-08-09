import unittest
from typing import Protocol


class Reader(Protocol):
    def get(self, key: str) -> str:
        ...


class MemoryReader:
    def get(self, key: str) -> str:
        return f"value:{key}"


def service(reader: Reader) -> str:
    return reader.get("T-1")


print(service(MemoryReader()))



from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Task:
    task_id: str


class TaskRepository(Protocol):
    def get(self, task_id: str) -> Task: # 返回的是领域对象 Task
        ...


class SpyRepository:
    def __init__(self) -> None:
        self.requested: list[str] = [] # 拿个小本本记下来

    def get(self, task_id: str) -> Task:
        self.requested.append(task_id) # 记录调用痕迹
        return Task(task_id)  # 返回假数据



def load_task(repo: TaskRepository, task_id: str) -> Task:
    return repo.get(task_id) # 只有纯粹的查询，没有任何 commit/rollback

class BoundaryTest(unittest.TestCase):
    def test_service_uses_repository_contract(self) -> None:
        repo = SpyRepository()
        self.assertEqual(load_task(repo, "T-9"), Task("T-9"))
        self.assertEqual(repo.requested, ["T-9"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
