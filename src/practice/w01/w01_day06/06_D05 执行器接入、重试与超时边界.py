# 标准库异步框架，内置事件循环	引入"异步运行时"
import asyncio

#协程函数：调用它不会执行函数体，只返回一个 coroutine 对象	拿到的是"说明书"，不是"执行结果"
async def operation() -> str:
    # 函数体要等 coroutine 真正被"跑"起来才会执行	内容待命
    return "completed"

#建立事件循环 → 调度 coroutine 运行到完成 → 拿到返回值 → 关闭循环
# 整个异步程序的"启动键"
print(asyncio.run(operation()))


import asyncio
from collections.abc import Awaitable, Callable

# operation: Callable[[], Awaitable[str]]：类型注解：operation 是"无参数、返回可等待对象"的函数	描述入参的形状
# async def twice：重试逻辑也写成协程	整个链路都是异步的
async def twice(operation: Callable[[], Awaitable[str]]) -> str:
    try:
        # await 让当前协程暂停，把控制权交回事件循环，等 operation 的结果回来再继续
        # 暂停 ≠ 阻塞，是"让位等待"
        return await operation()
    # 第一次超时 → 捕获 → 再试第二次
    # 重试的最小原型
    except TimeoutError:
        return await operation()


attempts = 0

# 模块级计数器：每次调用 +1；第一次抛 TimeoutError，第二次返回 "ok"
# 制造"时好时坏"的假操作
async def flaky() -> str:
    global attempts
    attempts += 1
    if attempts == 1:
        raise TimeoutError("temporary")
    return "ok"

# 实测输出 ok 2
# ok：结果对了，
# 2：计数证明确实尝试了 2 次	用证据说话
print(asyncio.run(twice(flaky)), attempts)



import asyncio
import unittest
from collections.abc import Awaitable, Callable

# 通用有限重试：入参操作 + 重试上限，返回 (结果, 尝试次数)
# 含义：把"尝试了几次"也交出来
async def run_bounded(
    operation: Callable[[], Awaitable[str]], retry_limit: int
) -> tuple[str, int]:
    attempts = 0
    while True:
        # 循环尝试，先计数再执行	每次尝试都有编号
        attempts += 1
        try:
            # 成功立即返回，带上尝试次数	成功路径最短
            return await operation(), attempts
        except TimeoutError:
            # 失败且次数超限才放弃——注意 > 不是 >=：
            # 第一次失败不算超限，语义是"失败后最多再试 retry_limit 次"（实测 retry_limit=2 → 总尝试 3 次）
            # 含义：有限重试的核心判定
            if attempts > retry_limit:
                raise

# 异步测试基类：每个测试自动带独立事件循环，不用手工 asyncio.run
# 异步测试的脚手架
class RetryTest(unittest.IsolatedAsyncioTestCase):
    async def test_one_retry_then_success(self) -> None:
        calls = 0
        #
        async def flaky() -> str:
            # 闭包里改外层局部变量
            # 计数尝试次数
            nonlocal calls
            calls += 1
            if calls == 1:
                raise TimeoutError("temporary")
            return "completed"
        # 契约测试 1：第一次失败、第二次成功，断言结果 + 恰好 2 次尝试	证明"有限重试成功"
        self.assertEqual(("completed", 2), await run_bounded(flaky, 1))

    async def test_timeout_is_not_infinite(self) -> None:
        async def always_timeout() -> str:
            raise TimeoutError("still unavailable")
        # 契约测试 2：永远超时的操作最终必须抛错	证明"不是无限重试"
        with self.assertRaises(TimeoutError):
            await run_bounded(always_timeout, 1)


if __name__ == "__main__":
    unittest.main()