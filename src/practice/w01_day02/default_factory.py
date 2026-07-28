import unittest
from dataclasses import field, dataclass
from uuid import UUID, uuid4


class Task:
    task_id:UUID = field(default_factory=uuid4)


@dataclass
class Job:
    job_id:UUID = field(default_factory=uuid4)

one = Job()
two = Job()
print(one.job_id,UUID)
print(one.job_id!=two.job_id)

print("======mid=========")

def parse_uuid(raw:object,field_name:str)->UUID:
    if not isinstance(raw,str):
        raise ValueError(f"{field_name} must be a UUID string")
    try:
        return UUID(raw)
    except ValueError as e:
        raise ValueError(f"{field_name} must be a UUID string") from e

print(parse_uuid("00000000-0000-0000-0000-000000000101", "task_id"))

print("======difficulty=========")

@dataclass
class Ticket():
    title:str
    ticket_id:UUID = field(default_factory=uuid4)

class TicketTest(unittest.TestCase):
    def test_default_ids_differ(self)->None:
        print(self.assertNotEqual(Ticket("a").ticket_id,Ticket("b").ticket_id))


    def test_fixed_id_makes_test_deterministic(self) -> None:
        fixed = UUID("00000000-0000-0000-0000-000000000201")
        print(self.assertEqual(fixed,Ticket("a").ticket_id))
# 为什么print 没有结果
# 这里有三个不同的问题。
# 1. assertNotEqual() 不会返回比较结果
# self.assertNotEqual(a, b)
# 它的行为是：
# 如果 a != b：测试通过，返回 None。
# 如果 a == b：抛出 AssertionError。
# 所以：
# print(self.assertNotEqual(a, b))
# 测试通过时相当于：
# print(None)
# 输出只会是：
# None
# 它不会输出 True，也不会输出两个 UUID。
# Java 的 JUnit 也一样：
# assertNotEquals(a, b);
# 返回类型是 void。断言的作用是决定测试通过或失败，不是计算并返回布尔结果。
# 2. 如果完全没有输出，可能没有启动 unittest
# 你贴出的代码只定义了测试类和测试方法，但没有主动调用它们。
# 直接运行 Python 文件时，还需要：
# if __name__ == "__main__":
#     unittest.main(verbosity=2)
# 或者通过 python3 -m unittest 运行测试。
# 定义：
# class TicketTest(unittest.TestCase):
# 不会自动执行里面的方法，就像 Java 中定义一个 JUnit 测试类并不等于已经启动测试运行器。
# 3. 第二个测试没有使用固定 UUID
# 你现在写的是：
# fixed = UUID("00000000-0000-0000-0000-000000000201")
# self.assertEqual(fixed, Ticket("a").ticket_id)
# 但：
# Ticket("a")
# 没有传入 ticket_id，所以 default_factory=uuid4 会生成一个新的随机 UUID。
# 执行逻辑是：
# fixed = 00000000-...-0201
# Ticket("a").ticket_id = 随机 UUID
# 固定 UUID != 随机 UUID
# 因此断言失败，print() 还没来得及执行就已经抛出 AssertionError。
# 要验证固定 UUID，需要在构造时注入：
# ticket = Ticket("a", fixed)
# self.assertEqual(ticket.ticket_id, fixed)
# 如果你想观察 UUID
# 把要观察的值先保存并打印，然后再断言：
# def test_default_ids_differ(self) -> None:
#     first = Ticket("a")
#     second = Ticket("b")
#
#     print("first:", first.ticket_id)
#     print("second:", second.ticket_id)
#
#     self.assertNotEqual(first.ticket_id, second.ticket_id)
# 输入：创建两个未指定 ID 的 Ticket。
# 程序做了什么：
# 每次构造都调用一次 uuid4()。
# 打印两个实际 UUID。
# 断言两个 UUID 不同。
# 输出类似：
# first: 550e8400-e29b-41d4-a716-446655440000
# second: b74e19c2-7b96-4e10-8db5-04a7afda7f91
# UUID 每次运行都会不同。
# 固定 ID 测试可以先观察：
# def test_fixed_id_makes_test_deterministic(self) -> None:
#     fixed = UUID("00000000-0000-0000-0000-000000000201")
#     ticket = Ticket("a", fixed)
#
#     print("fixed:", fixed)
#     print("actual:", ticket.ticket_id)
#
#     self.assertEqual(ticket.ticket_id, fixed)
# 核心结论：
# assertEqual 和 assertNotEqual 是验证工具。成功时返回 None，失败时抛出异常。如果想看具体值，应在断言之前单独 print()。
if __name__ == '__main__':
    unittest.main()