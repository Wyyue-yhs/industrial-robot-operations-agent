
# max_attempts(retry_limit)：把"额外重试次数"换算成"总尝试次数"。
def max_attempts(retry_limit: int) -> int:
    # 1 + retry_limit：第一次尝试不是重试——所以总尝试 = 首次 1 次 + 重试 N 次。
    return 1 + retry_limit

# [max_attempts(value) for value in range(4)]：
# 列表推导式——对 range(4) 的每个值（0、1、2、3）调用函数，收集结果。
# retry_limit=0 得 1、=1 得 2、=2 得 3、=3 得 4 → [1, 2, 3, 4]。
print([max_attempts(value) for value in range(4)])
# 运行输出：`[1, 2, 3, 4]`。逐行说明：0～3 额外重试对应 1～4 总尝试。

print("middle")

def attempt_numbers(retry_limit: int) -> list[int]:
    # if retry_limit not in range(4): raise ValueError(...)：
    # 防御性校验——预算必须在 0..3 之间，
    # 否则直接抛 ValueError。
    # 好处是"快速失败"：参数错早报，而不是带着非法预算跑出奇怪的结果。
    if retry_limit not in range(4):
        raise ValueError("retry_limit must be 0..3")
    # list(range(1, retry_limit + 2))：
    # 生成尝试编号列表。retry_limit=2 时是 range(1, 4) → [1, 2, 3]。
    return list(range(1, retry_limit + 2))
# 为什么是 +2 而不是 +1？因为 range 的上界不包含：range(1, 4) 只含 1、2、3。
# 最后一次尝试的编号是 retry_limit + 1 = 3，要让 3 被包含，上界必须写到 4，
# 即 retry_limit + 2。
# 结果 [1, 2, 3] 的含义：尝试编号 1 是首次，编号 2、3 是两次重试。

print(attempt_numbers(2))
# 运行输出：`[1, 2, 3]`。逐行说明：range 上界不包含，因此 `+2` 产生最后一次尝试。


print("difficult")

import unittest

# simulate_failures(retry_limit)：模拟一个"每次尝试都失败"的循环（最坏情况），
# 返回 (总尝试次数, 总睡眠次数) 这个元组。
def simulate_failures(retry_limit: int) -> tuple[int, int]:
    attempts = 0
    sleeps = 0
    # while True:：无限循环，靠内部判断退出。
    while True:
        # attempts += 1：每次循环先尝试一次。
        attempts += 1
        # if attempts > retry_limit: return attempts, sleeps：
        # 预算判断——尝试次数一旦超过重试预算，说明"重试机会用完了"，认输返回。
        if attempts > retry_limit:
            return attempts, sleeps
        # sleeps += 1：没超预算 → 这次尝试失败了，睡一觉再重试，睡眠计数 +1。
        sleeps += 1
# 推演 retry_limit=2（实测轨迹）：
#
# 第 1 次尝试：attempts=1，1 > 2？否 → 失败，sleeps=1
# 第 2 次尝试：attempts=2，2 > 2？否 → 失败，sleeps=2
# 第 3 次尝试：attempts=3，3 > 2？是 → 返回 (3, 2)

class BudgetTest(unittest.TestCase):
    def test_zero_retry_means_one_attempt(self) -> None:
        # 推演 retry_limit=0：第 1 次尝试 1 > 0 → 直接返回 (1, 0)——零重试 = 只尝试一次、一次都不睡。
        #
        # 测试：两个边界值用例把换算钉死——(0次重试 → 1次尝试0次睡眠)、(2次重试 → 3次尝试2次睡眠)。
        self.assertEqual(simulate_failures(0), (1, 0))

    # 推演 retry_limit=2（实测轨迹）：
    #
    # 第 1 次尝试：attempts=1，1 > 2？否 → 失败，sleeps=1
    # 第 2 次尝试：attempts=2，2 > 2？否 → 失败，sleeps=2
    # 第 3 次尝试：attempts=3，3 > 2？是 → 返回 (3, 2)

    def test_two_retries_mean_three_attempts_two_sleeps(self) -> None:
        self.assertEqual(simulate_failures(2), (3, 2))


if __name__ == "__main__":
    unittest.main(verbosity=2)