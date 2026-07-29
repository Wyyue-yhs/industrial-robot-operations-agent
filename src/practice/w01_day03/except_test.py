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
        if operation == "known":
            raise TaskError("known")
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