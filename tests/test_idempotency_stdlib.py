"""D03：idempotency 验收测试（unittest，纯标准库）。

规格：教程第 6 节表格（10 项）。
运行：cd 工程 && PYTHONPATH=src python -m unittest tests.test_idempotency_stdlib -v
"""

import unittest
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

from industrial_task_service.domain import (
    InspectionTask,
    TaskStatus,
    parse_inspection_task,
)
from industrial_task_service.errors import DuplicateTask
from industrial_task_service.idempotency import (
    IdempotencyConflict,
    IdempotencyRecord,
    InMemoryIdempotentTaskRepository,
    canonical_json,
    request_fingerprint,
)

NOW = datetime.now(timezone.utc)


def payload(retry_limit: int = 1) -> dict:
    """合法请求体（deadline 必须晚于 created_at，域模型不变量）。"""
    return {
        "workstation_id": "WS-03",
        "deadline": (NOW + timedelta(hours=1)).isoformat(),
        "priority": "normal",
        "retry_limit": retry_limit,
    }


def make_task(task_id: UUID | None = None) -> InspectionTask:
    return parse_inspection_task(
        {**payload(), "task_id": str(task_id or uuid4())}, created_at=NOW
    )


class IdempotencyTest(unittest.TestCase):
    def make_repo(self, before_commit=None):
        return InMemoryIdempotentTaskRepository(before_commit or (lambda: None))

    # ------------------------------------------------------------
    # 1. 字典顺序不影响 canonical JSON 和 fingerprint（单元 2）
    # ------------------------------------------------------------
    def test_01_dict_order_does_not_affect_fingerprint(self) -> None:
        a = {"retry_limit": 1, "priority": "normal", "workstation_id": "WS-03"}
        b = {"workstation_id": "WS-03", "priority": "normal", "retry_limit": 1}
        self.assertEqual(canonical_json(a), canonical_json(b))
        self.assertEqual(request_fingerprint(a), request_fingerprint(b))

    # ------------------------------------------------------------
    # 2. NaN / 非 JSON 对象被拒绝（单元 2 困难案例）
    # ------------------------------------------------------------
    def test_02_nan_rejected(self) -> None:
        with self.assertRaises(ValueError):
            canonical_json({"n": float("nan")})
        with self.assertRaises(ValueError):
            request_fingerprint({"n": float("nan")})

    def test_02_nan_and_non_json_object_are_rejected(self) -> None:
        with self.assertRaisesRegex(
                ValueError,
                "payload must be finite JSON data",
        ):
            canonical_json({"n": float("nan")})

        with self.assertRaisesRegex(
                ValueError,
                "payload must be finite JSON data",
        ):
            canonical_json({"value": object()})
    # ------------------------------------------------------------
    # 3. 首请求同时创建 task 和 record（单元 5）
    # ------------------------------------------------------------
    def test_03_first_request_creates_task_and_record(self) -> None:
        repo = self.make_repo()
        task = make_task()
        out = repo.create_once(
            key="request-301",
            fingerprint=request_fingerprint(payload()),
            task=task,
            response_body={"id": str(task.task_id)},
        )
        self.assertEqual(out.created, True)
        self.assertEqual((repo.task_count, repo.record_count), (1, 1))

    # ------------------------------------------------------------
    # 4. 同 Key 同 payload 返回原任务（单元 4 重放分支）
    # ------------------------------------------------------------
    def test_04_replay_same_key_payload(self) -> None:
        repo = self.make_repo()
        task = make_task()
        p = payload()
        repo.create_once(
            key="k", fingerprint=request_fingerprint(p), task=task,
            response_body={"id": "1"},
        )
        out2 = repo.create_once(
            key="k", fingerprint=request_fingerprint(p), task=make_task(),
            response_body={"id": "2"},
        )
        self.assertEqual(out2.created, False)
        self.assertEqual(out2.task.task_id, task.task_id)
        self.assertEqual(repo.task_count, 1)

    def test_06_invalid_key_and_fingerprint_have_no_side_effects(self) -> None:
        repo = self.make_repo()

        with self.assertRaises(ValueError):
            repo.create_once(
                key="   ",
                fingerprint=request_fingerprint(payload()),
                task=make_task(),
                response_body={},
            )

        self.assertEqual(
            (repo.task_count, repo.record_count),
            (0, 0),
        )

        with self.assertRaisesRegex(
                ValueError,
                "fingerprint must be a SHA-256 hex digest",
        ):
            repo.create_once(
                key="request-301",
                fingerprint="z" * 64,
                task=make_task(),
                response_body={},
            )

        self.assertEqual(
            (repo.task_count, repo.record_count),
            (0, 0),
        )
    # ------------------------------------------------------------
    # 5. 同 Key 不同 payload 冲突（单元 4 冲突分支）
    # ------------------------------------------------------------
    def test_05_conflict_same_key_diff_payload(self) -> None:
        repo = self.make_repo()
        repo.create_once(
            key="k", fingerprint=request_fingerprint(payload(1)),
            task=make_task(), response_body={},
        )
        with self.assertRaises(IdempotencyConflict):
            repo.create_once(
                key="k", fingerprint=request_fingerprint(payload(2)),
                task=make_task(), response_body={},
            )

    # ------------------------------------------------------------
    # 6. 空 Key 无副作用（单元 7 闸①）
    # ------------------------------------------------------------
    def test_06_blank_key_no_side_effects(self) -> None:
        repo = self.make_repo()
        with self.assertRaises(ValueError):
            repo.create_once(
                key="   ", fingerprint=request_fingerprint(payload()),
                task=make_task(), response_body={},
            )
        self.assertEqual((repo.task_count, repo.record_count), (0, 0))

    # ------------------------------------------------------------
    # 7. commit 前故障回滚两者（单元 6）
    # ------------------------------------------------------------
    def test_07_commit_failure_rolls_back_both(self) -> None:
        def fail() -> None:
            raise RuntimeError("injected commit failure")

        repo = self.make_repo(before_commit=fail)
        with self.assertRaises(RuntimeError):
            repo.create_once(
                key="k", fingerprint=request_fingerprint(payload()),
                task=make_task(), response_body={},
            )
        self.assertEqual((repo.task_count, repo.record_count), (0, 0))

    # ------------------------------------------------------------
    # 8. 新 Key 重复 task_id 拒绝（单元 7 闸③）
    # ------------------------------------------------------------
    def test_08_new_key_duplicate_task_id_rejected(self) -> None:
        repo = self.make_repo()
        task = make_task()
        repo.create_once(
            key="a", fingerprint=request_fingerprint(payload()),
            task=task, response_body={},
        )
        with self.assertRaises(DuplicateTask):
            repo.create_once(
                key="b", fingerprint=request_fingerprint(payload()),
                task=task, response_body={},
            )
        self.assertEqual(repo.record_count, 1)

    # ------------------------------------------------------------
    # 9. response_body 每次返回新对象（单元 8）
    # ------------------------------------------------------------
    def test_09_response_body_returns_new_object(self) -> None:
        rec = IdempotencyRecord(
            key="k", fingerprint="0" * 64, task_id=uuid4(),
            status_code=201, response_json='{"a": 1}',
        )
        r1 = rec.response_body()
        r2 = rec.response_body()
        self.assertIsNot(r1, r2)
        r1["a"] = 999
        self.assertEqual(rec.response_body()["a"], 1)

    # ------------------------------------------------------------
    # 10. Repository 仍可保存 W01 状态转换和事件（单元 8）
    # ------------------------------------------------------------
    def test_10_w01_four_methods_kept(self) -> None:
        repo = self.make_repo()
        task = make_task()
        repo.create(task)
        self.assertEqual(repo.get(task.task_id).task_id, task.task_id)
        updated, ev = task.transition_to(TaskStatus.APPROVED, NOW)
        repo.save_transition(updated, ev)
        self.assertEqual(len(repo.list_events(task.task_id)), 1)


if __name__ == "__main__":
    unittest.main()
