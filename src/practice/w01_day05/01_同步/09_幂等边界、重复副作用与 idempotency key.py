# idempotent_create(store, key)：幂等创建——store 是"登记簿"，key 是"身份证号"
def idempotent_create(store: dict[str, str], key: str) -> str:
   # if key not in store：这个 key 我处理过吗？
   # 没处理过 → 创建结果 f"job-{len(store) + 1}"（当前登记数 + 1，第一个就是 job-1）并登记；
   # 处理过 → 跳过创建。
   if key not in store:
        store[key] = f"job-{len(store) + 1}"
   #     return store[key]：两种情况都返回"这个 key 对应的结果"。
   return store[key]


jobs: dict[str, str] = {}
# 两次调用都输出 job-1：结果一致，而且第二次没有重复创建（len(store) 停在 1，没有 job-2）。
print(idempotent_create(jobs, "K-1"))
print(idempotent_create(jobs, "K-1"))



print("middle")
# Gateway：模拟"远程任务网关"——start 本应真的去远端启动一个任务。
class Gateway:
    def __init__(self) -> None:
        # results：key → 结果缓存；
        # side_effect_count：副作用计数器，每"真去远程"一次就 +1。
        self.results: dict[str, str] = {}
        self.side_effect_count = 0
    # start(key)：命中缓存 → 直接返回旧结果（不再碰远程）；
    # 未命中 → 计数器 +1（真实远程调用）、生成结果、缓存、返回。
    def start(self, key: str) -> str:
        if key in self.results:
            return self.results[key]
        self.side_effect_count += 1
        result = f"remote-{self.side_effect_count}"
        self.results[key] = result
        return result

# 输出 remote-1 / remote-1 / 1：两次调用结果相同，但副作用只发生了一次——计数器就是"有没有真调远程"的探针。
# 看流程图：
gateway = Gateway()
print(gateway.start("task:T-1"))
print(gateway.start("task:T-1"))
print(gateway.side_effect_count)

print("difficult")
import unittest


class Gateway:
    def __init__(self) -> None:
        self.results: dict[str, str] = {}
        self.effects = 0
    #execute(idempotency_key)：带幂等键的执行。核心逻辑和前面完全一样（命中缓存→复用；
    # 未命中→副作用+1→生成→缓存）。
    def execute(self, idempotency_key: str) -> str:
        if idempotency_key in self.results:
            return self.results[idempotency_key]
        self.effects += 1
        result = f"R-{self.effects}"
        self.results[idempotency_key] = result
        return result


class IdempotencyTest(unittest.TestCase):
    # 测试 1（同一键）："T-1:approve" 执行两次 → first == second（结果一致）且 effects == 1（副作用只发生一次）。
    def test_same_key_reuses_result_and_side_effect(self) -> None:
        gateway = Gateway()
        first = gateway.execute("T-1:approve")
        second = gateway.execute("T-1:approve")
        self.assertEqual(first, second)
        self.assertEqual(gateway.effects, 1)
    # 测试 2（不同意图）："T-1:approve" 和 "T-1:start" 各执行一次 → effects == 2（不同意图各自执行，不会被错误复用）。
    def test_different_intent_uses_different_key(self) -> None:
        gateway = Gateway()
        gateway.execute("T-1:approve")
        gateway.execute("T-1:start")
        self.assertEqual(gateway.effects, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
