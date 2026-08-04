# tests/test_executor_stdlib.py
import asyncio
import io
import json
import logging
import unittest

from industrial_task_service.executor import (
    PermanentExecutionError,
    TransientExecutionError,
    execute_with_retry,
)


def logger_and_stream() -> tuple[logging.Logger, io.StringIO]:
    stream = io.StringIO()
    logger = logging.Logger("executor-test")
    handler = logging.StreamHandler(stream)
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    return logger, stream


def read_events(stream: io.StringIO) -> list[dict[str, object]]:
    return [json.loads(line) for line in stream.getvalue().splitlines()]


class ExecutorTests(unittest.IsolatedAsyncioTestCase):
    async def test_first_attempt_success_has_required_log_fields(self) -> None:
        logger, stream = logger_and_stream()
        cleanups: list[str] = []

        async def operation() -> str:
            return "inspection-ok"

        result = await execute_with_retry(
            operation,
            task_id="task-001",
            correlation_id="corr-001",
            timeout_s=1.0,
            retry_limit=0,
            logger=logger,
            cleanup=lambda: cleanups.append("done"),
        )
        self.assertEqual((result.status, result.attempts), ("completed", 1))
        self.assertEqual(cleanups, ["done"])
        for event in read_events(stream):
            self.assertTrue(
                {"event_type", "task_id", "correlation_id", "attempt"}
                <= event.keys()
            )

    async def test_transient_error_retries_once_then_succeeds(self) -> None:
        logger, stream = logger_and_stream()
        calls = 0
        delays: list[float] = []

        async def operation() -> str:
            nonlocal calls
            calls += 1
            if calls == 1:
                raise TransientExecutionError("gateway busy")
            return "inspection-ok"

        async def fake_sleep(delay_s: float) -> None:
            delays.append(delay_s)

        result = await execute_with_retry(
            operation,
            task_id="task-001",
            correlation_id="corr-001",
            timeout_s=1.0,
            retry_limit=2,
            logger=logger,
            sleep=fake_sleep,
        )
        self.assertEqual((result.status, result.attempts), ("completed", 2))
        self.assertEqual(delays, [0.05])
        event_types = [event["event_type"] for event in read_events(stream)]
        self.assertIn("retry_scheduled", event_types)

    async def test_retry_exhaustion_has_exact_attempt_budget(self) -> None:
        logger, stream = logger_and_stream()
        calls = 0
        delays: list[float] = []

        async def operation() -> str:
            nonlocal calls
            calls += 1
            raise TransientExecutionError("gateway busy")

        async def fake_sleep(delay_s: float) -> None:
            delays.append(delay_s)

        result = await execute_with_retry(
            operation,
            task_id="task-001",
            correlation_id="corr-001",
            timeout_s=1.0,
            retry_limit=2,
            logger=logger,
            sleep=fake_sleep,
        )
        self.assertEqual((result.status, result.attempts), ("retry_exhausted", 3))
        self.assertEqual(calls, 3)
        self.assertEqual(delays, [0.05, 0.1])
        self.assertEqual(
            read_events(stream)[-2]["event_type"],
            "retry_exhausted",
        )

    async def test_permanent_error_is_not_retried(self) -> None:
        logger, stream = logger_and_stream()
        calls = 0

        async def operation() -> str:
            nonlocal calls
            calls += 1
            raise PermanentExecutionError("safety interlock")

        with self.assertRaisesRegex(PermanentExecutionError, "interlock"):
            await execute_with_retry(
                operation,
                task_id="task-001",
                correlation_id="corr-001",
                timeout_s=1.0,
                retry_limit=3,
                logger=logger,
            )
        self.assertEqual(calls, 1)
        self.assertEqual(
            read_events(stream)[-2]["event_type"],
            "permanent_failure",
        )

    async def test_total_timeout_returns_terminal_result(self) -> None:
        logger, stream = logger_and_stream()

        async def operation() -> str:
            await asyncio.sleep(0.05)
            return "too-late"

        result = await execute_with_retry(
            operation,
            task_id="task-001",
            correlation_id="corr-001",
            timeout_s=0.001,
            retry_limit=0,
            logger=logger,
        )
        self.assertEqual((result.status, result.attempts), ("timed_out", 1))
        self.assertEqual(read_events(stream)[-2]["event_type"], "timed_out")

    async def test_cancellation_is_logged_cleaned_and_propagated(self) -> None:
        logger, stream = logger_and_stream()
        started = asyncio.Event()
        blocker = asyncio.Event()
        cleanups: list[str] = []

        async def operation() -> str:
            started.set()
            await blocker.wait()
            return "unreachable"

        running = asyncio.create_task(
            execute_with_retry(
                operation,
                task_id="task-001",
                correlation_id="corr-001",
                timeout_s=1.0,
                retry_limit=0,
                logger=logger,
                cleanup=lambda: cleanups.append("done"),
            )
        )
        await started.wait()
        running.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await running
        self.assertEqual(cleanups, ["done"])
        self.assertEqual(read_events(stream)[-2]["event_type"], "cancelled")

    async def test_invalid_budget_and_blank_ids_are_rejected(self) -> None:
        logger, _ = logger_and_stream()

        async def operation() -> str:
            return "unreachable"

        with self.assertRaisesRegex(ValueError, "invalid execution budget"):
            await execute_with_retry(
                operation,
                task_id="task-001",
                correlation_id="corr-001",
                timeout_s=0.0,
                retry_limit=4,
                logger=logger,
            )
        with self.assertRaisesRegex(ValueError, "must not be blank"):
            await execute_with_retry(
                operation,
                task_id=" ",
                correlation_id="corr-001",
                timeout_s=1.0,
                retry_limit=0,
                logger=logger,
            )


if __name__ == "__main__":
    unittest.main()