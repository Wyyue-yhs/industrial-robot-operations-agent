import unittest
from typing import Protocol, runtime_checkable


@runtime_checkable
class Closer(Protocol):
    def close(self) -> None:
        raise RuntimeError("declaration only")


from typing import Protocol, runtime_checkable


@runtime_checkable
class Pinger(Protocol):
    def ping(self) -> str:
        raise RuntimeError("declaration only")


class Robot:
    def ping(self) -> str:
        return "pong"


print(isinstance(Robot(), Pinger))



from typing import Protocol, runtime_checkable


@runtime_checkable
class Loader(Protocol):
    def load(self, key: str) -> str:
        raise RuntimeError("declaration only")


class WrongLoader:
    def load(self) -> int:
        return 42


print(isinstance(WrongLoader(), Loader))


print("======difficulty=========")
@runtime_checkable
class Loader(Protocol):
    def load(self, key: str) -> str:
        raise RuntimeError("declaration only")

class GoodLoader:
    def load(self, key: str) -> str:
        return key.upper()


class LoaderTest(unittest.TestCase):
    def test_shape_smoke(self) -> None:
        self.assertIsInstance(GoodLoader(), Loader)

    def test_behavior_contract(self) -> None:
        self.assertEqual(GoodLoader().load("r1"), "R1")


print("======Corporate Projects=========")

from typing import Protocol, runtime_checkable


@runtime_checkable
class HealthCheckPlugin(Protocol):
    def check(self) -> str:
        ...


class RobotHealthPlugin:
    def check(self) -> str:
        return "robot-ok"

# this class dont have check（）
class BrokenPlugin:
    def run(self) -> str:
        return "running"

def validate_plugin(plugin: object) -> HealthCheckPlugin:
    if not isinstance(plugin, HealthCheckPlugin):
        raise TypeError("plugin must provide check()")
    return plugin


plugin = validate_plugin(RobotHealthPlugin())
print(plugin.check()) #robot-ok
validate_plugin(BrokenPlugin()) #TypeError: plugin must provide check()

if __name__ == "__main__":
    unittest.main()



