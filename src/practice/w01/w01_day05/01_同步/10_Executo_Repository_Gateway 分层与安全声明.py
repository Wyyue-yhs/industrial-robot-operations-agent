# 导入两个抽象类型。
from collections.abc import Awaitable, Callable

# Callable[[], Awaitable[str]]：这是一个类型签名，意思是——"一个零参数、返回值是 Awaitable[str] 的可调用对象"。
# 翻译成大白话："给我一个异步操作，它不需要参数，最终能拿出一串文字（str）"。

# executor(operation)：执行器——它只做一件事：await operation() 并原样返回结果。
async def executor(operation: Callable[[], Awaitable[str]]) -> str:
    return await operation()

print("middle")
import asyncio


class FakeGateway:
    # FakeGateway.inspect(task_id)：模拟远程网关的检查方法，返回 "inspected:T-1"。
    async def inspect(self, task_id: str) -> str:
        return f"inspected:{task_id}"


async def main() -> None:
    gateway = FakeGateway()
    # operation：一个闭包——它捕获了外层的 gateway，
    # 把"调用 gateway.inspect("T-1")"这个具体动作包成了一个零参数异步函数。
    # 这个 operation 的形状正好符合 Callable[[], Awaitable[str]]。
    async def operation() -> str:
        return await gateway.inspect("T-1")
    # print(await operation()) → inspected:T-1。
    print(await operation())


asyncio.run(main())

print("difficult")
import unittest
from collections.abc import Awaitable, Callable

# execute：和第一段完全一样——纯中转：不 catch、不转换、不记录，只是 await operation() 并原样返回。
async def execute(operation: Callable[[], Awaitable[str]]) -> str:
    return await operation()


class BoundaryTest(unittest.IsolatedAsyncioTestCase):
    # 测试 1（正常路径）：operation 记录 calls.append("gateway") 后返回 "ok"。
    # 断言结果正确、且 calls == ["gateway"]——证明 execute 除了调用 operation，
    # 没有做任何多余的事（没有二次调用、没有偷偷改结果）。
    async def test_executor_only_calls_operation(self) -> None:
        calls: list[str] = []

        async def operation() -> str:
            calls.append("gateway")
            return "ok"

        self.assertEqual(await execute(operation), "ok")

        self.assertEqual(calls, ["gateway"])

        #测试 2（错误路径）：operation 直接抛 RuntimeError("gateway unavailable")。
        # 因为 execute 不拦截异常，错误原样穿透到调用方，
        # assertRaisesRegex(RuntimeError, "gateway") 捕获并验证错误信息包含 "gateway"。
    #     测试名（test_gateway_error_propagates_without_repository_types）
    #     把意图写在名字里：网关错误要原样传播，执行器不需要知道任何具体仓储类
    async def test_gateway_error_propagates_without_repository_types(self) -> None:
        async def operation() -> str:
            raise RuntimeError("gateway unavailable")

        with self.assertRaisesRegex(RuntimeError, "gateway"):
            await execute(operation)


if __name__ == "__main__":
    unittest.main(verbosity=2)