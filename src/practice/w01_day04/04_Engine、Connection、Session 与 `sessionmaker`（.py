class FakeSession:
    def __enter__(self) -> "FakeSession":
        print("open")
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        print("close")


with FakeSession():
    print("work")


# 解释：从 Python 标准库 collections.abc（抽象基类集合）中导入 Callable。
# Callable 用于类型提示（Type Hinting），
# 表示一个“可调用对象”（比如函数、方法或实现了 __call__ 的类）。
from collections.abc import Callable

# 解释：定义一个名为 FakeSession 的类。这个类模拟了一个会话（Session）对象。
class FakeSession2:
    # 解释：定义类的构造函数（初始化方法）。
    # 它接收两个参数：self（实例本身）和 name（类型为字符串）。
    # -> None 是类型提示，表示该方法没有返回值。
    def __init__(self, name: str) -> None:
        self.name = name

    # 解释：实现上下文管理器协议的__enter__魔术方法。
    # 当使用 with 语句进入该对象的代码块时，会自动调用此方法。
    # 返回类型提示为 "FakeSession"（使用字符串是为了支持前向引用）。
    def __enter__(self) -> "FakeSession2":
        return self # 返回了自己（也就是 FakeSession 实例本身）
    # 解释：实现上下文管理器协议的 __exit__ 魔术方法。
    # 当离开 with 代码块时（无论是正常结束还是发生异常），都会自动调用此方法，通常用于清理资源。

    def __exit__(self, exc_type, exc, traceback) -> None:
        # exc_type, exc, traceback：如果 with 块内发生了异常
        # ，这三个参数会接收异常的类型、异常值和追踪信息；
        #    如果没有异常，它们均为 None。
        return None

# 解释：定义一个名为 read_once 的函数。
# 参数 factory 的类型提示为 Callable[[], FakeSession]：表示 factory 是一个可调用对象，它不需要参数（第一个 []），并且返回一个 FakeSession 实例（第二个 FakeSession）。
# -> str：表示该函数最终返回一个字符串。
def read_once(factory: Callable[[], FakeSession2]) -> str:
    with factory() as session:
        return session.name
# 解释：
# 首先调用 factory()，创建一个 FakeSession 实例。
# 使用 with 语句管理这个实例的上下文。这会触发实例的 __enter__ 方法。
# __enter__ 返回的 self 被赋值给变量 session。

# 解释：获取 session 对象的 name 属性并返回。当执行到这里并退出函数时，会自动触发 session 的 __exit__ 方法。

print(read_once(lambda: FakeSession2("session-1"))) #session-1
# 解释：
# lambda: FakeSession("session-1")：创建一个匿名函数（Lambda 表达式），它没有参数，执行时返回一个名为 "session-1" 的 FakeSession 实例。
# 将这个匿名函数作为 factory 参数传递给 read_once 函数。
# read_once 执行后返回字符串 "session-1"。
# print() 将结果打印到控制台。最终输出：session-1。

class FakeSession:
    def __init__(self, name: str) -> None:
        print(f"[初始化] 正在建造名为 {name} 的会话...")
        self.name = name

    def __enter__(self) -> "FakeSession":
        print(f"[进门 __enter__] 进入 {self.name}，发放通行证！")
        return self  # 把自己交给 with 语句中的 as 变量

    def __exit__(self, exc_type, exc, traceback) -> None:
        print(f"[出门 __exit__] 离开 {self.name}，清理资源，锁门！")
        return None

def read_once(factory):
    print("--- 准备进入 with 语句 ---")
    with factory() as session:
        print(f"--- 正在 with 内部工作，当前名字是: {session.name} ---")
        return session.name
    print("--- 已经出了 with 语句 ---") # 注意：因为上面 return 了，这行不会执行

print("开始运行程序：\n")
result = read_once(lambda: FakeSession("session-1"))
print(f"\n最终拿到的结果是: {result}")


import unittest


class FakeSession3:
    def __init__(self, closed: list[str]) -> None:
        self.closed = closed

    def __enter__(self) -> "FakeSession3":
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        self.closed.append("closed")


def failing_read(closed: list[str]) -> None:
    with FakeSession3(closed):
        raise RuntimeError("query failed")


class SessionScopeTest(unittest.TestCase):
    def test_session_closes_on_failure(self) -> None:
        closed: list[str] = []
        with self.assertRaisesRegex(RuntimeError, "query"):
            failing_read(closed)
        self.assertEqual(closed, ["closed"])


if __name__ == "__main__":
    unittest.main(verbosity=2)