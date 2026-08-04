def remaining(deadline: float, now: float) -> float:
    return max(0.0, deadline - now)


print(remaining(10.0, 7.25)) #运行输出：`2.75

# remaining(deadline, now)：普通函数，算"距截止还剩多少时间"。
# deadline - now：用"截止时刻"减"当前时刻"得剩余秒数。
# max(0.0, ...)：防止负数——如果已经过了截止时间，返回 0.0 而不是负值。这是一种防御性写法：调用方永远拿不到"负的剩余时间"。
# 为什么这个函数好？因为它是纯函数：不碰全局变量、不读真实时钟、不产生副作用，同样的输入永远给出同样的输出。测试它就像测计算器，100% 可预测。
# 大白话：这是一个"计算器"，不是"微波炉"——你按什么键它就出什么数，不会因为它今天心情不好而给出不同答案。


print("====middle=====")
class FakeClock:
    # def __init__(self)：创建时钟时把内部时间 now 设为 100.0（随便挑的基准值）。
    def __init__(self) -> None:
        self.now = 100.0
    # def __call__(self) -> float：魔法方法 __call__，
    # 让"对象可以像函数一样被调用"——clock() 就等价于"取当前时间"，返回 self.now。
    # 它的接口长得和真实的 time.time() 一模一样，所以能无缝替换真实时钟。
    def __call__(self) -> float:
        return self.now

# clock = FakeClock()：造出一个假时钟。
clock = FakeClock()
# deadline = clock() + 5.0：取当前时间（100.0）加 5 秒，得到截止时刻 105.0。
# 注意：deadline 是一个快照，只计算这一次，之后不会跟着时钟变。
deadline = clock() + 5.0
# clock.now += 1.5：手动拨表——假装时间过去了 1.5 秒，现在 clock() 返回 101.5。
clock.now += 1.5
# print(deadline - clock())：105.0 - 101.5 = 3.5。输出 3.5。
print(deadline - clock())
#运行输出：`3.5`。逐行说明：Fake 允许测试控制时间，不依赖真实等待；deadline 只创建一次。

print("====difficult=====")
import asyncio
import unittest

#async def run_with_total_timeout(operation, timeout_s: float) -> str：
# 一个"包装器"——给任何协程套上超时，返回 str 类型的结果。
async def run_with_total_timeout(operation, timeout_s: float) -> str:
    try:
        # async with asyncio.timeout(timeout_s)：超时闹钟（Python 3.11+ 语法）。
        # 进入 async with 块时开始计时，
        # 如果块内的协程在 timeout_s 秒内没跑完，事件循环会取消它并抛 TimeoutError；
        # 跑完了就正常退出，什么也不发生。
        async with asyncio.timeout(timeout_s):
            # return await operation()：真正执行目标协程，把结果原样返回（如果没超时的话）。
            return await operation()
    #     except TimeoutError:：捕获超时异常，
    #     返回兜底字符串 "timed_out"——这就是"总超时必须有终态结果"的含义：
    #     要么成功返回，要么超时返回兜底值，绝不允许无限挂起。
    except TimeoutError:
        return "timed_out"


class TimeoutTest(unittest.IsolatedAsyncioTestCase):
    # 测试部分：operation 故意 sleep(0.02) 秒（20 毫秒），
    # 超时只给 0.001 秒（1 毫秒）——必然超时。
    # 断言结果等于 "timed_out"。刚才实测通过（... ok）。
    async def test_total_timeout_has_terminal_result(self) -> None:
        async def operation() -> str:
            # operation 故意 sleep(0.02) 秒（20 毫秒），
            await asyncio.sleep(0.02)
            return "too-late"

        self.assertEqual(
            #  超时只给 0.001 秒（1 毫秒）——必然超时。
            await run_with_total_timeout(operation, 0.001),
            "timed_out",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)