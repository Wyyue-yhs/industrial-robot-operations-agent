class TaskError(Exception):
    pass


class TaskNotFound(TaskError):
    pass



try:
    raise TaskNotFound("T-9") #TaskNotFound T-9
except TaskError as exc:
    print(type(exc).__name__, str(exc))


class RepositoryFailure(TaskError):
    pass


def boundary(operation: object) -> None:
    try:
        # 检查传入值是否等于字符串 `"known"`。
        if operation == "known":
            # 如果相等，主动创建并抛出一个 `TaskError`。
            # 一旦执行 `raise`，当前正常流程立即停止，Python开始寻找匹配的 `except`。
            raise TaskError("known")
        # 如果 `operation` 不是 `"known"`，前面的 `if` 不执行，于是程序继续到这里，主动抛出 `OSError`。
        #
        # 所以该函数只有两条路径：
        # operation == "known" → TaskError
        # 其他所有输入         → OSError
        raise OSError("disk")
    except TaskError:
        raise
    except Exception as exc:
        raise RepositoryFailure("repository failed") from exc



print("=======difficulty=======")

import unittest


class AppError(Exception):
    pass


class NotFound(AppError):
    pass


class Failure(AppError):
    pass


def call(mode: str) -> None:
    try:
        if mode == "missing":
            raise NotFound("missing")
        if mode == "io":
            raise IOError("offline")

    except AppError:
        raise
    except Exception as exc:
        raise Failure("unexpected") from exc


class ExceptionOrderTest(unittest.TestCase):
    def test_known_is_not_relabelled(self) -> None:
        with self.assertRaises(NotFound):
            call("missing")

    def test_unknown_is_wrapped(self) -> None:
        with self.assertRaises(Failure) as caught:
            call("io")
        self.assertIsInstance(caught.exception.__cause__, OSError)


if __name__ == "__main__":
    unittest.main()