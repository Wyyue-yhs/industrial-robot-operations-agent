
# try:
#     repository.create(task)
# except TaskError:
#     raise
# except Exception as exc:
#     raise RepositoryFailure("create failed") from exc


class Failure(Exception):
    pass


class FailingRepository:
    def create(self, value: str) -> None:
        raise OSError("disk unavailable")


def register(repository: FailingRepository, value: str) -> None:
    try:
        repository.create(value)
    except Exception as exc:
        raise Failure("create failed") from exc

# 逐行解释：具体 Repository 抛未知 I/O 错误；
# Service 转成稳定 Failure；最外层仍能从 `__cause__` 看到原 OSError。
try:
    register(FailingRepository(), "T-1")
except Failure as exc:
    print(type(exc.__cause__).__name__)


class AppError(Exception):
    pass


class NotFound(AppError):
    pass


class Failure(AppError):
    pass


def get(repository: object, key: str) -> str:
    try:
        return repository.get(key)
    except AppError:
        raise
    except Exception as exc:
        raise Failure("get failed") from exc


import unittest


class RepositoryFailure(Exception):
    pass


class Repository2:
    def save(self, value: str) -> None:
        return None


class Service:
    def __init__(self, repository: Repository2) -> None:
        self._repository = repository

    def transition(self, current: str, target: str) -> str:
        if (current, target) != ("pending", "approved"):
            raise ValueError("illegal transition")
        updated = target
        try:
            self._repository.save(updated)
        except Exception as exc:
            raise RepositoryFailure("save failed") from exc
        return updated


class ServiceBoundaryTest(unittest.TestCase):
    def test_domain_error_is_not_repository_failure(self) -> None:
        with self.assertRaisesRegex(ValueError, "illegal transition"):
            Service(Repository2()).transition("pending", "running")


if __name__ == "__main__":
    unittest.main()