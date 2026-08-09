class FakeClock:
    # __init__：造钟时把内部时间 value 设为 0.0。
    def __init__(self) -> None:
        self.value = 0.0
    # __call__：魔法方法，让对象可以像函数一样被调用——clock() 返回当前假时间。
    # 接口和 time.time() 一模一样。
    def __call__(self) -> float:
        return self.value

# clock() → 0.0；手动把 value 改成 2.5 后，clock() → 2.5。
clock = FakeClock()
print(clock()) #0.0
clock.value = 2.5
print(clock()) #2.5

print("middle")

import asyncio


class FakeClock:
    def __init__(self) -> None:
        self.value = 0.0
        self.delays: list[float] = []

    def __call__(self) -> float:
        return self.value

    # 新增两个成员：delays（睡眠记录本）和 async def sleep(delay)（假睡眠）。
    # sleep 干两件事：① 把 delay 记进 delays（观测：谁要来睡多久）；
    # ② value += delay（拨表：假时间直接前进 delay 秒）。
    async def sleep(self, delay: float) -> None:
        self.delays.append(delay)
        self.value += delay


async def main() -> None:
    clock = FakeClock()
    # await clock.sleep(1.5)：睡 1.5 秒 → value 从 0.0 变 1.5、delays 变成 [1.5]。
    await clock.sleep(1.5)

    #输出：1.5 [1.5]
    print(clock(), clock.delays)


asyncio.run(main())


print("difficult")
import unittest


class FakeClock3:
    # FakeClock3：value 从 10.0 起步；sleep 只做"拨表"（value += delay），不带记录本——更精简。
    def __init__(self) -> None:
        self.value = 10.0

    def __call__(self) -> float:
        return self.value
    # sleep 只做"拨表"（value += delay），不带记录本——更精简。
    async def sleep(self, delay: float) -> None:
        self.value += delay

# wait_if_budget_allows(clock, deadline, delay)：预算守卫——"当前时间 + 想等的时长，会不会超过截止时刻？"
async def wait_if_budget_allows(clock: FakeClock3, deadline: float, delay: float) -> bool:
    # if clock() + delay > deadline: return False：超预算 → 拒绝，不睡，返回 False。
    if clock() + delay > deadline:
        return False
    # 否则 await clock.sleep(delay) 睡这一觉（假时间前进），返回 True。
    await clock.sleep(delay)
    return True


class ClockInjectionTest(unittest.IsolatedAsyncioTestCase):
    # 测试 1（超预算）：clock()=10.0，deadline=10.5，delay=1.0 → 10.0+1.0=11.0 > 10.5 → 返回 False；
    # 且 clock() 仍是 10.0（拒绝 = 没睡 = 时间没动）。✓
    async def test_delay_that_crosses_deadline_is_rejected(self) -> None:
        clock = FakeClock3()
        self.assertFalse(await wait_if_budget_allows(clock, 10.5, 1.0))
        self.assertEqual(clock(), 10.0)
    # 测试 2（预算内）：clock()=10.0，deadline=11.0，delay=0.5 → 10.0+0.5=10.5 ≤ 11.0 → 睡 0.5，返回 True；
    # clock() 变成 10.5（睡了 = 时间前进了）。✓
    async def test_delay_inside_budget_advances_fake_time(self) -> None:
        clock = FakeClock3()
        self.assertTrue(await wait_if_budget_allows(clock, 11.0, 0.5))
        self.assertEqual(clock(), 10.5)


if __name__ == "__main__":
    unittest.main(verbosity=2)