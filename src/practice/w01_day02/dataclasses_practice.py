import unittest
from dataclasses import dataclass, replace, FrozenInstanceError


@dataclass
class Coordinate:
    x:int
    y:int


first = Coordinate(1,2)
second = Coordinate(3,4)
third = Coordinate(3,4)

print(first)
print(second)
print(third)
print(second==first)
print(first is second)

print(third==second)
print(third is second)

print("=====middle======")
# mid
@dataclass
class Task:
  id:str
  status:str


taskOld = Task("T-1",status="ready")
print(taskOld)
new = replace(taskOld, status="pending")
print(taskOld.status,new.status)
third = Task(id="1",status="running")
print(third)


print("=====diff======")
# diff
@dataclass(frozen=True)
class Route:
  stations:tuple[str,...]
  active: bool = True

class RouteTest(unittest.TestCase):
    def test_assignment_is_rejected(self)->None:
        route = Route(("a","b"))
        # with self.assertRaises(FrozenInstanceError):
            # route.active = False #会报错
    def test_replace_keeps_original(self)->None:
        route = Route(("a","b"))
        new = replace(route, active=False)
        self.assertTrue(route.active)
        self.assertFalse(new.active)
