class MemoryRepository:
    def __init__(self) -> None:
        self._items: dict[str, str] = {}


class DuplicateItem(Exception):
    pass


class MemoryRepository1:
    def __init__(self) -> None:
        self._items: dict[str, str] = {}

    def create(self, key: str, value: str) -> None:
        if key in self._items:
            raise DuplicateItem(key)
        self._items[key] = value

    def get(self, key: str) -> str:
        return self._items[key]


repository = MemoryRepository1()
repository.create("T-1", "pending")
print(repository.get("T-1"))



class NotFound(Exception):
    pass


class MemoryRepository2:
    def __init__(self) -> None:
        self._items: dict[str, str] = {}

    def get(self, key: str) -> str:
        try:
            return self._items[key]
        except KeyError as exc:
            raise NotFound(key) from exc


try:
    MemoryRepository2().get("missing")
except NotFound as exc:
    print(type(exc).__name__, type(exc.__cause__).__name__)

    import unittest


class Duplicate(Exception):
    pass


class MemoryRepository3:
    def __init__(self) -> None:
        self._items: dict[str, str] = {}

    def create(self, key: str, value: str) -> None:
        if key in self._items:
            raise Duplicate(key)
        self._items[key] = value

    def count(self) -> int:
        return len(self._items)


class RepositoryTest(unittest.TestCase):
    def test_duplicate(self) -> None:
        repository = MemoryRepository3()
        repository.create("T-1", "pending")
        with self.assertRaises(Duplicate):
            repository.create("T-1", "pending")

    def test_instances_do_not_share_dictionary(self) -> None:
        first = MemoryRepository3()
        second = MemoryRepository3()
        first.create("T-1", "pending")
        self.assertEqual((first.count(), second.count()), (1, 0))


if __name__ == "__main__":
    unittest.main()