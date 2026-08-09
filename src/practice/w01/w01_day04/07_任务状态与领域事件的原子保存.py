def valid_transition(current: str, before: str, after: str) -> bool:
    return current == before and before != after

# 运行输出：`True`
print(valid_transition("PENDING", "PENDING", "APPROVED"))


def stage_transition(
    #   tasks: 里面存的是state
    tasks: dict[str, str],
    events: list[tuple[str, str, str]],
    task_id: str,
    before: str,
    after: str,
) -> tuple[dict[str, str], list[tuple[str, str, str]]]:
    if task_id not in tasks:
        raise KeyError(task_id)
    if tasks[task_id] != before:
        raise RuntimeError("stale transition")
    new_tasks = dict(tasks)
    new_events = list(events)
    new_tasks[task_id] = after
    new_events.append((task_id, before, after))
    return new_tasks, new_events


print(stage_transition({"T-1": "PENDING"}, [], "T-1", "PENDING", "APPROVED"))



import unittest
from collections.abc import Callable

# 类似一个 `@Transactional` Service 同时更新 Entity 和插入 EventEntity。
# Python 的事务块放在 Repository 适配器内部。
# 误区是 D05 执行器直接拿 Session 自己提交，这会让执行策略与数据库实现耦合。
class AtomicRepository:
    def __init__(
        self,
        before_event_commit: Callable[[], None] | None = None,
    ) -> None:
        self.tasks = {"T-1": "PENDING"}
        self.events: list[tuple[str, str, str]] = []

        self.before_event_commit = before_event_commit

    def save_transition(self, before: str, after: str) -> None:
        if self.tasks["T-1"] != before:
            raise RuntimeError("stale transition")
        # 1. 复印：创建暂存区（深/浅拷贝）
        staged_tasks = dict(self.tasks)
        staged_events = list(self.events)
        # 2. 涂改：在暂存区进行修改
        staged_tasks["T-1"] = after
        # 在暂存区修改了 tasks 之后，但在追加 events 和最终提交之前
        if self.before_event_commit is not None:
            self.before_event_commit()# 执行回调，如果这里报错，后面的代码全不执行！

        staged_events.append(("T-1", before, after))

        # 3. 提交：只有走到最后一步，才替换正式引用！
        self.tasks = staged_tasks
        self.events = staged_events


class AtomicRepositoryTest(unittest.TestCase):
    def test_success_commits_both(self) -> None:
        repo = AtomicRepository()
        repo.save_transition("PENDING", "APPROVED")
        self.assertEqual(repo.tasks["T-1"], "APPROVED")
        self.assertEqual(len(repo.events), 1)

    def test_event_failure_rolls_back_both(self) -> None:
        def fail() -> None:
            raise RuntimeError("event insert failed")

        repo = AtomicRepository(fail)
        with self.assertRaisesRegex(RuntimeError, "event"):
            repo.save_transition("PENDING", "APPROVED")
        self.assertEqual(repo.tasks["T-1"], "PENDING")
        self.assertEqual(repo.events, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)