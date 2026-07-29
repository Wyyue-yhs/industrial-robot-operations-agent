import unittest
from typing import Protocol

from rich import protocol


class Greeter(Protocol):
    def greet(self, name: str) -> str:
        raise RuntimeError("declaration only")


class FriendlyRobot:
    def greet(self, name: str) -> str:
        return f"hello, {name}"


def welcome(greeter: Greeter) -> str:
    return greeter.greet("operator")


print(welcome(FriendlyRobot()))

class CounterStore(Protocol):
    def increment(self, key: str) -> int:
        raise RuntimeError("declaration only")

class DictionaryCounter:
    def __init__(self)->None:
        self._values =  dict[str, int] = {}

    def increment(self, key: str) -> int:
        self._values[key] =self._values.get(key,0)+ 1
        return self._values[key]

def count_once (store: CounterStore) -> int:
    return store.increment("robot")

print(count_once(DictionaryCounter()))


print("=difficulty==")

class NameRepository(Protocol):
    def get(self, item_id: int) -> str:
        raise RuntimeError("declaration only")

class MemoryNames:
    def get(self,item_id: int) -> str:
        return {1: "arm"}[item_id]

class FixedNames:
    def get(self, item_id: int) -> str:
        return "fixture"



def load_upper(rep:NameRepository,item:int)->str:
    return rep.get(item).upper()

class SubstitutionTest(unittest.TestCase):
    def test_substitution(self)->None:
        self.assertEqual(load_upper(MemoryNames(),1), "ARM")

        self.assertEqual(load_upper(FixedNames(),1), "FIXTURE")

if __name__ == '__main__':
    print(count_once(DictionaryCounter()))

