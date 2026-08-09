items = ["before"]
staged = list(items)
staged.append("after")
items = staged
print(items)  #['before', 'after']



def append_atomically(items: list[str], value: str, fail: bool) -> list[str]:
#     在Python中，staged = list(items)
# 并不是简单的“引用赋值”，而是“复制了一份新对象”！
    staged = list(items)
    staged.append(value)
    if fail:
        raise RuntimeError("before commit")
    return staged

# 逐行说明：异常发生前没有覆盖正式引用，模拟回滚后的外部可见状态。
original = ["before"]
try:
    original = append_atomically(original, "after", True)
except RuntimeError:
    pass
print(original) #['before']



import unittest


class MemoryUnitOfWork:
    def __init__(self) -> None:
        self.tasks = {"T-1": "PENDING"}
        self.events: list[str] = []

    def transition(self, fail_before_event: bool) -> None:
        staged_tasks = dict(self.tasks)
        staged_events = list(self.events)
        staged_tasks["T-1"] = "APPROVED"
        if fail_before_event:
            raise RuntimeError("event insert failed")
        staged_events.append("T-1:PENDING->APPROVED")
        self.tasks = staged_tasks
        self.events = staged_events


class TransactionTest(unittest.TestCase):
    def test_failure_keeps_both_old_states(self) -> None:
        uow = MemoryUnitOfWork()
        with self.assertRaisesRegex(RuntimeError, "event"):
            uow.transition(True)
        self.assertEqual(uow.tasks["T-1"], "PENDING")
        self.assertEqual(uow.events, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
