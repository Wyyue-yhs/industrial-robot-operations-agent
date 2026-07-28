import copy
import unittest
from collections.abc import Mapping


def require_name(payload: Mapping[str,object]) -> str:
    raw = payload["name"]
    if not isinstance(raw,str):
        raise ValueError("name must be a string")
    return raw.strip()


def parse_station(payload: Mapping[str,object]) -> str:
    if "station_id" not in payload:
        raise ValueError("missing fields: station_id")
    raw = payload["station_id"]
    if not isinstance(raw,str) or not raw.strip():
        raise ValueError("station_id must be non-blank text")
    return raw.strip()

print(parse_station({"station_id":"   SEYT-9    "}))


print("====middle=====")
REQUIRED = {"task_id", "workstation_id", "priority"}
def missing_fields(payload: Mapping[str,object]) -> list[str]:
    return sorted(REQUIRED.difference(
        payload
    ))

print(missing_fields({"task_id":"   SEYT-9    "}))


print("====difficulty=====")

def parse_label(payload: Mapping[str,object]) -> str:
    missing = {"label"}.difference(payload)
    if missing:
        raise ValueError("missing fields: {}".format(missing))
    raw = payload["label"]

    if not isinstance(raw,str) or not raw.strip():
        raise ValueError("label must be a string")

    return raw.strip().upper()

class ParserTest(unittest.TestCase):
    def test_normalizes_without_mutating(self) -> None:
        payload = {"label": " robot ", "meta": {"tags": ["raw"]}}
        before = copy.deepcopy(payload)
        self.assertEqual(parse_label(payload),"ROBOT")
        self.assertEqual(payload, before)

    def test_missing_is_stable_value_error(self)-> None:
        with self.assertRaisesRegex(ValueError,"missing fields"):
            parse_label({})

if __name__ == '__main__':
    unittest.main()





