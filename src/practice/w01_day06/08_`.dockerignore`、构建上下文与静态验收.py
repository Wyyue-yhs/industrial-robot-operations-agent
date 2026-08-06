import unittest                                      # ①
# 把中等案例的逻辑包成函数，输入任意文本输出缺失集合	可复用、可测试
def missing_ignore_rules(text: str) -> set[str]:     # ②
    lines = {                                        # ③
        line.strip()
        for line in text.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }
    # 同样的集合差逻辑，直接返回	函数即"尺子"
    return {".env", ".git", "__pycache__", ".local"} - lines  # ④

class DockerIgnoreTest(unittest.TestCase):           # ⑤
    # 构造一个缺 .env/.local 的不完整规则文本，断言缺口精确是 {"env", ".local"}
    # 锁死"缺口必须被准确报告"
    def test_secret_and_local_state_are_required(self) -> None:  # ⑥
        text = ".git\n__pycache__\n"                 # ⑦
        self.assertEqual({".env", ".local"}, missing_ignore_rules(text))  # ⑧
