class TransientExecutionError(RuntimeError):
    pass
# class TransientExecutionError(RuntimeError): pass：
# 自定义一个异常类，名字的意思是"瞬时执行错误"——比如服务器暂时繁忙、网络抖动、数据库连接池暂时满了。
# pass 表示不需要额外逻辑，它存在的意义就是当一个独特的"标签"。

# def retryable(exc: Exception) -> bool：决策函数——"这个异常值得再试一次吗？"
def retryable(exc: Exception) -> bool:
    # isinstance(exc, TransientExecutionError)：问一句"你是瞬时节流这一族的吗？"
    return isinstance(exc, TransientExecutionError)

# 两个输出：TransientExecutionError("busy")（瞬时）→ True，值得重试；
# ValueError("bad input")（参数错误）→ False，重试一万遍参数还是错的。
print(retryable(TransientExecutionError("busy"))) #True

print(retryable(ValueError("bad input"))) #False


print("middle")
from enum import Enum

# from enum import Enum：导入枚举工具。
# class Decision(Enum): RETRY = "RETRY"; PROPAGATE = "PROPAGATE"：定义一个枚举——两个命名常量：RETRY（重试）和 PROPAGATE（向上传播、不重试）。
# 比第一段的 True/False 更"会说人话"：看到 Decision.RETRY 就知道意图，而且以后想加 RETRY_BACKOFF（退避重试）之类的选项也不用改函数签名。
class Decision(Enum):
    RETRY = "RETRY"
    PROPAGATE = "PROPAGATE"


class TransientExecutionError(RuntimeError):
    pass

# classify(exc) -> Decision：分类器——瞬时错误返回 RETRY，其他一律返回 PROPAGATE。
def classify(exc: Exception) -> Decision:
    if isinstance(exc, TransientExecutionError):
        return Decision.RETRY
    return Decision.PROPAGATE

# classify(RuntimeError("unknown")).value：喂一个没见过的 RuntimeError——输出 PROPAGATE。
print(classify(RuntimeError("unknown")).value)
# 运行输出：`PROPAGATE`。逐行说明：未知错误采用保守默认；避免异常越宽、重试越多。



print("difficult")
import unittest


class TransientExecutionError(RuntimeError):
    pass


class PermanentExecutionError(RuntimeError):
    pass


def may_retry(exc: Exception) -> bool:
    # return type(exc) is TransientExecutionError：注意！
    # 这里不是 isinstance，而是精确类型比较 type(x) is。这是本段最细的考点，看对比图：
    return type(exc) is TransientExecutionError


class ClassificationTest(unittest.TestCase):
    def test_transient_is_retryable(self) -> None:
        self.assertTrue(may_retry(TransientExecutionError("busy")))

    def test_permanent_and_unknown_are_not_retryable(self) -> None:
        # PermanentExecutionError：新增"永久错误"家族（参数非法、数据损坏、权限不足——重试毫无意义）。
        self.assertFalse(may_retry(PermanentExecutionError("interlock")))
        #
        self.assertFalse(may_retry(ValueError("bad request")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
