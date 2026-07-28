import unittest

from attr import dataclass


@dataclass(frozen=True)
class Station:
    station_id: str

    def _post_init__(self) -> None:
        cleaned = self.station_id.strip()
        if not cleaned:
            raise ValueError("Station ID cannot be blank")
        object.__setattr__(self, "station_id", cleaned)


@dataclass(frozen=True)
class Workstation:
    workstation_id: str

    def _post_init__(self) -> None:
        if not isinstance(self.workstation_id, str):
            raise ValueError("Workstation ID must be text")

        cleaned = self.workstation_id.strip()
        if not cleaned:
            raise ValueError("Workstation ID cannot be blank")
        object.__setattr__(self, "workstation_id", cleaned)


@dataclass(frozen=True)
class RetryPolicy:
    retry_limit: int

    def _post_init__(self) -> None:
        if(isinstance(self.retry_limit, bool)
        or not isinstance(self.retry_limit, int)
        or not 0<=self.retry_limit<=3
        ):
         raise ValueError("Retry limit must be an integer between 0 and 3")


print(RetryPolicy(0),RetryPolicy(3))

print("======diffculty=====")

@dataclass(frozen=True)
class Command:
    name: str
    retries: int

    def _post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Command name cannot be blank")
        if type(self.retries) is not int or not 0<=self.retries<=3:
            raise ValueError("Command retries must be an integer between 0 and 3")

        object.__setattr__(self,"name",self.name.strip())

class CommandTest(unittest.TestCase):
    def test_normalizes_name(self) -> None:
        self.assertEqual(Command(" inspect ", 0).name, "inspect")

    def test_bool_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "retries"):
            Command("inspect", True)


if __name__ == "__main__":
    unittest.main()







