import unittest
from unittest import result

from industrial_task_service.attempt import record_attempt


class RecordAttemptTest(unittest.TestCase):
    def test_calls_do_not_share_state(self) -> None:
        self.assertEqual(len(record_attempt("wo-1", "ok")), 1)
        self.assertEqual(len(record_attempt("wo-2", "failed")), 1)

    def test_normalizes_without_mutating_existing(self) -> None:
        existing = [{"order_id": "WO-0", "status": "FAILED"}]
        result = record_attempt(" wo-1 ", "OK", existing)
        self.assertEqual(existing, [{"order_id": "WO-0", "status": "FAILED"}])
        self.assertEqual(result[-1], {"order_id": "WO-1", "status": "SUCCEEDED"})

    def test_invalid_inputs_raise(self) -> None:
        with self.assertRaisesRegex(ValueError, "order_id must not be blank"):
            record_attempt("   ", "ok")
        with self.assertRaisesRegex(ValueError, "unsupported status"):
            record_attempt("WO-1", "running")

    def test_failed_status_raise(self) -> None:
        result = record_attempt("wo-2", "Failed ")

        self.assertEqual(result, [{"order_id": "WO-2", "status": "FAILED"}])


if __name__ == "__main__":
    unittest.main()