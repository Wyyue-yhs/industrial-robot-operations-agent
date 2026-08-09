import unittest

# **上层（业务）的语言**：`DuplicateTask`（任务重复）
class DuplicateTask(RuntimeError):
    pass

class ConnectionFailure(RuntimeError):
    pass


# **底层（数据库）的语言**：`IntegrityFailure("uq_tasks_external_id")`（唯一键冲突）。
class IntegrityFailure(RuntimeError):
    pass

def create(existing: set[str], task_id: str) -> None:
    if task_id in existing:
        raise DuplicateTask(task_id)
    existing.add(task_id)


def adapter_create(raise_integrity: bool) -> None:
    try:
        if raise_integrity:
            raise IntegrityFailure("uq_tasks_external_id")
    except IntegrityFailure as exc:
        raise DuplicateTask("T-1") from exc


def translate_create_error(exc: Exception) -> None:
    if isinstance(exc, IntegrityFailure):
        raise DuplicateTask("duplicate task") from exc
    raise RuntimeError("database unavailable") from exc


items = {"T-1"}
try:
    create(items, "T-1")
except DuplicateTask as exc:
    print(type(exc).__name__, str(exc))

print("======================")

# 运行输出：`IntegrityFailure`。`from exc` 让上层看到领域异常，同时 traceback 保留根因。
try:
    adapter_create(True)
except DuplicateTask as exc:
    print(type(exc.__cause__).__name__)  # 输出：IntegrityFailure


print("======================")
class TranslationTest(unittest.TestCase):
    def test_integrity_becomes_duplicate(self) -> None:
        with self.assertRaises(DuplicateTask):
            translate_create_error(IntegrityFailure("unique"))

    def test_connection_is_not_disguised_as_duplicate(self) -> None:
        with self.assertRaisesRegex(RuntimeError, "unavailable"):
            translate_create_error(ConnectionFailure("refused"))


if __name__ == "__main__":
    unittest.main(verbosity=2)