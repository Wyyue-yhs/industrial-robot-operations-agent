import unittest
from collections.abc import Callable


class MemoryStore:
    def __init__(self) -> None:
        self.items: dict[str, str] = {}

    def create(self, key: str, value: str) -> None:
        if key in self.items:
            raise ValueError("duplicate")
        self.items[key] = value

    def get(self, key: str) -> str:
        return self.items[key]


class StoreContract:
    factory: Callable[[], MemoryStore]

    def assert_contract(self) -> None:
        store = self.factory()
        store.create("T-1", "pending")
        self.assertEqual(store.get("T-1"), "pending")
        with self.assertRaises(ValueError):
            store.create("T-1", "again")


class MemoryStoreTest(StoreContract, unittest.TestCase):
    factory = MemoryStore

    def test_contract(self) -> None:
        self.assert_contract()


if __name__ == "__main__":
    unittest.main()