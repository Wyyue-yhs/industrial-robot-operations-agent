class Service:
    def __init__(self, repository: object) -> None:
        self._repository = repository



from typing import Protocol


class Store(Protocol):
    def save(self, value: str) -> None:
        raise RuntimeError("declaration only")


class RecordingStore:
    def __init__(self) -> None:
        self.values: list[str] = []

    def save(self, value: str) -> None:
        self.values.append(value)


class Service1:
    def __init__(self, store: Store) -> None:
        self._store = store

    def register(self, value: str) -> None:
        self._store.save(value)


store = RecordingStore()
Service1(store).register("T-1")
print(store.values)


print("====middle====")
from typing import Protocol


class Lookup(Protocol):
    def get(self, key: str) -> str:
        raise RuntimeError("declaration only")


class UpperService:
    def __init__(self, lookup: Lookup) -> None:
        self._lookup = lookup

    def execute(self, key: str) -> str:
        return self._lookup.get(key).upper()


class StubLookup:
    def get(self, key: str) -> str:
        return f"value:{key}"


print(UpperService(StubLookup()).execute("r1"))

print("====difficulty====")

import unittest
from typing import Protocol


class Repository(Protocol):
    def get(self, key: str) -> str:
        raise RuntimeError("declaration only")

    def save(self, value: str) -> None:
        raise RuntimeError("declaration only")


class RecordingRepository:
    def __init__(self) -> None:
        self.calls: list[str] = []

    def get(self, key: str) -> str:
        self.calls.append(f"get:{key}")
        return "pending"

    def save(self, value: str) -> None:
        self.calls.append(f"save:{value}")


class TransitionService:
    def __init__(self, repository: Repository) -> None:
        self._repository = repository

    def run(self, key: str) -> None:
        current = self._repository.get(key)
        self._repository.save(f"{current}->running")


class InjectionTest(unittest.TestCase):
    def test_order(self) -> None:
        repository = RecordingRepository()
        TransitionService(repository).run("T-1")
        self.assertEqual(
            repository.calls,
            ["get:T-1", "save:pending->running"],
        )


if __name__ == "__main__":
    unittest.main()