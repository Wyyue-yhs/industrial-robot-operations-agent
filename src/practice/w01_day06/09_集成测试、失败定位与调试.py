import json

line = '{"ok": true, "task_id": "t-001"}'
payload = json.loads(line)
print(payload["ok"] is True)




import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as directory:
    path = Path(directory) / "state.json"
    path.write_text('{"tasks": {}}', encoding="utf-8")
    print(path.exists(), path.parent.name != "")




import contextlib
import io
import json
import unittest


def main(argv: list[str]) -> int:
    if argv == ["get", "missing"]:
        print(json.dumps({"ok": False, "error": {"code": "TASK_NOT_FOUND"}}))
        return 4
    print(json.dumps({"ok": True}))
    return 0


class CliIntegrationTest(unittest.TestCase):
    def invoke(self, argv: list[str]) -> tuple[int, dict[str, object]]:
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            code = main(argv)
        return code, json.loads(stream.getvalue())

    def test_not_found_contract(self) -> None:
        code, body = self.invoke(["get", "missing"])
        self.assertEqual(4, code)
        self.assertEqual("TASK_NOT_FOUND", body["error"]["code"])


if __name__ == "__main__":
    unittest.main()