import unittest
from enum import Enum

class Status(str,Enum):
    Ready = 'ready'
    Busy = 'busy'


def parse_status(raw: object)->Status:
    if not isinstance(raw, str):
        raise ValueError("status must be text")
    try:
        return Status(raw)
    except ValueError as e:
        raise ValueError("status must be text") from e


class StatusTest(unittest.TestCase):
    def test_parse_status(self) -> None:
        self.assertEqual(parse_status('Ready').value, Status.Ready)

    def test_unknown_value_keeps_cause(self) -> None:
        with self.assertRaises(ValueError) as caught:
         parse_status("paused")
        self.assertIsInstance(caught.exception.__cause__, ValueError)

if __name__ == '__main__':
    unittest.main()

