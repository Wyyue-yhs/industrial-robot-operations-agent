

# backoff(base, failed_attempt)：输入"基础时长"和"第几次失败后的重试"，返回该等多久。
def backoff(base: float, failed_attempt: int) -> float:
    # base * (2 ** (failed_attempt - 1))：
    # 指数公式——failed_attempt=1 时 2^0=1（等 1 倍 base），
    # =2 时 2^1=2（2 倍），=3 时 2^2=4（4 倍）……每重试一次，等待时间翻倍。
    return base * (2 ** (failed_attempt - 1))

# [backoff(0.05, attempt) for attempt in (1, 2, 3)]：
# 对第 1、2、3 次重试分别计算 → [0.05, 0.1, 0.2]。
print([backoff(0.05, attempt) for attempt in (1, 2, 3)])
# [0.05, 0.1, 0.2]

print("middle")
import math


def validate_base_delay(value: float) -> float:
    #math.isfinite(value)：判断是不是有限数——把 inf（正无穷）、-inf、nan（非数）全部拦下。
    # value <= 0：再排除非正数（0 秒和负数都没意义）。
    # 两个条件任一成立 → 抛 ValueError("invalid base delay")；否则原样返回。
    if not math.isfinite(value) or value <= 0:
        raise ValueError("invalid base delay")
    return value

# float("inf") 是正无穷 → isfinite 为 False → 打印 invalid base delay。
for value in (0.05, float("inf")):
    try:
        print(validate_base_delay(value))
    except ValueError as exc:
        print(exc)

# 0.05
# invalid base delay

print("difficult")
import asyncio
import unittest

# schedule_delays(retry_limit, sleep)：
# 第二个参数 sleep 是"睡眠函数"——函数也能当参数传
# （和之前 FakeClock 的 __call__ 异曲同工）。
# 调用方塞真的 asyncio.sleep 就是真睡；塞假的就"假睡"。
async def schedule_delays(retry_limit: int, sleep) -> list[float]:
    delays: list[float] = []
    # for failed_attempt in range(1, retry_limit + 1)：
    # 遍历第 1 次到第 N 次重试（retry_limit=3 → 1、2、3）。
    for failed_attempt in range(1, retry_limit + 1):
        # 循环体：算 delay → 记进 delays → await sleep(delay) 睡这一觉。
        delay = 0.05 * (2 ** (failed_attempt - 1))
        delays.append(delay)
        await sleep(delay)
    #     返回 delays：完整退避序列。
    return delays


class BackoffTest(unittest.IsolatedAsyncioTestCase):
    # 测试核心：fake_sleep 不真睡，只把收到的 delay 记进 observed。
    # 于是 schedule_delays 跑起来毫秒级完成，同时我们拿到了它"请求睡眠"的完整记录。
    async def test_fake_sleep_observes_exact_sequence(self) -> None:
        observed: list[float] = []

        async def fake_sleep(delay: float) -> None:
            observed.append(delay)

        calculated = await schedule_delays(3, fake_sleep)
        # 两个断言：calculated == [0.05, 0.1, 0.2]（公式算得对），
        # observed == calculated（假睡眠实际收到的序列和计算的一模一样）
        # ——证明退避被精确执行，不是大概、而是分毫不差。实测 ok。
        self.assertEqual(calculated, [0.05, 0.1, 0.2])
        self.assertEqual(observed, calculated)


if __name__ == "__main__":
    unittest.main(verbosity=2)