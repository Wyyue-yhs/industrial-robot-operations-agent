# tests/test_week1_integration.py
import asyncio
from contextlib import redirect_stdout
from datetime import datetime, timedelta
from io import StringIO
import json
import logging
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from uuid import uuid4

from industrial_task_service.application import TaskService
from industrial_task_service.cli import main
from industrial_task_service.domain import InspectionTask, TaskStatus
from industrial_task_service.errors import (
    DuplicateTask,
    TaskConflict,
    TaskNotFound,
)
from industrial_task_service.executor import (
    PermanentExecutionError,
    TransientExecutionError,
    execute_with_retry,
)
from industrial_task_service.file_repository import JsonStateRepository
from industrial_task_service.repository import TaskRepository


NOW = datetime.fromisoformat("2026-08-01T09:00:00+00:00")
DEADLINE = NOW + timedelta(hours=1)
TRANSITION_AT = NOW + timedelta(minutes=5)


def make_task() -> InspectionTask:
    return InspectionTask("ws-01", DEADLINE, NOW)


def quiet_logger() -> logging.Logger:
    logger = logging.Logger(f"week01-test-{uuid4()}")
    logger.addHandler(logging.NullHandler())
    return logger


class DomainRepositoryTests(unittest.TestCase):
    def test_domain_rejects_blank_workstation(self) -> None:
        with self.assertRaisesRegex(ValueError, "must not be blank"):
            InspectionTask("   ", DEADLINE, NOW)

    def test_terminal_task_cannot_restart(self) -> None:
        cancelled, _ = make_task().transition_to(
            TaskStatus.CANCELLED,
            TRANSITION_AT,
        )
        with self.assertRaisesRegex(ValueError, "illegal transition"):
            cancelled.transition_to(
                TaskStatus.RUNNING,
                TRANSITION_AT + timedelta(minutes=1),
            )

    def test_json_repository_satisfies_protocol_and_round_trips(self) -> None:
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        repository = JsonStateRepository(Path(temporary.name) / "state.json")
        self.assertIsInstance(repository, TaskRepository)
        task = make_task()
        repository.create(task)
        self.assertEqual(repository.get(task.task_id), task)

    def test_repository_duplicate_and_missing_are_stable_errors(self) -> None:
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        repository = JsonStateRepository(Path(temporary.name) / "state.json")
        task = make_task()
        repository.create(task)
        with self.assertRaises(DuplicateTask):
            repository.create(task)
        with self.assertRaises(TaskNotFound) as caught:
            repository.get(uuid4())
        self.assertIsInstance(caught.exception.__cause__, KeyError)

    def test_save_transition_round_trips_d02_event(self) -> None:
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        repository = JsonStateRepository(Path(temporary.name) / "state.json")
        task = make_task()
        repository.create(task)
        approved, event = task.transition_to(
            TaskStatus.APPROVED,
            TRANSITION_AT,
        )
        repository.save_transition(approved, event)
        self.assertEqual(repository.get(task.task_id), approved)
        self.assertEqual(repository.list_events(task.task_id), (event,))

    def test_stale_transition_is_rejected(self) -> None:
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        repository = JsonStateRepository(Path(temporary.name) / "state.json")
        task = make_task()
        repository.create(task)
        approved, approved_event = task.transition_to(
            TaskStatus.APPROVED,
            TRANSITION_AT,
        )
        repository.save_transition(approved, approved_event)
        cancelled, cancelled_event = task.transition_to(
            TaskStatus.CANCELLED,
            TRANSITION_AT + timedelta(minutes=1),
        )
        with self.assertRaises(TaskConflict):
            repository.save_transition(cancelled, cancelled_event)


class ServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = TemporaryDirectory()
        path = Path(self.temporary.name) / "state.json"
        repository = JsonStateRepository(path)
        self.service = TaskService(repository)

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def test_create_uses_d02_parser_and_has_no_transition_event(self) -> None:
        task = self.service.create_task(" ws-01 ", DEADLINE, NOW, 0)
        self.assertEqual(task.workstation_id, "ws-01")
        self.assertEqual(task.status, TaskStatus.PENDING)
        self.assertEqual(self.service.list_events(task.task_id), ())

    def test_cancel_saves_d02_event_through_repository(self) -> None:
        task = self.service.create_task("ws-01", DEADLINE, NOW, 0)
        cancelled, event = self.service.cancel_task(
            task.task_id,
            TRANSITION_AT,
        )
        self.assertEqual(cancelled.status, TaskStatus.CANCELLED)
        self.assertEqual(event.from_status, TaskStatus.PENDING)
        self.assertEqual(event.to_status, TaskStatus.CANCELLED)
        self.assertEqual(self.service.list_events(task.task_id), (event,))


class ServiceAsyncTests(unittest.IsolatedAsyncioTestCase):
    async def test_execute_integrates_retry_and_state_machine(self) -> None:
        with TemporaryDirectory() as directory:
            repository = JsonStateRepository(Path(directory) / "state.json")
            service = TaskService(repository)
            task = service.create_task("ws-01", DEADLINE, NOW, 1)
            calls = 0
            delays: list[float] = []

            async def operation() -> str:
                nonlocal calls
                calls += 1
                if calls == 1:
                    raise TransientExecutionError("temporary")
                return "inspection-ok"

            async def fake_sleep(delay: float) -> None:
                delays.append(delay)

            completed, result = await service.execute(
                task.task_id,
                operation,
                occurred_at=TRANSITION_AT,
                correlation_id="service-success",
                logger=quiet_logger(),
                sleep=fake_sleep,
            )
            self.assertEqual(completed.status, TaskStatus.COMPLETED)
            self.assertEqual(result.attempts, 2)
            self.assertEqual(delays, [0.05])
            transitions = [
                (event.from_status, event.to_status)
                for event in service.list_events(task.task_id)
            ]
            self.assertEqual(
                transitions,
                [
                    (TaskStatus.PENDING, TaskStatus.APPROVED),
                    (TaskStatus.APPROVED, TaskStatus.RUNNING),
                    (TaskStatus.RUNNING, TaskStatus.COMPLETED),
                ],
            )

    async def test_permanent_failure_is_saved_as_d02_event(self) -> None:
        with TemporaryDirectory() as directory:
            repository = JsonStateRepository(Path(directory) / "state.json")
            service = TaskService(repository)
            task = service.create_task("ws-01", DEADLINE, NOW, 0)

            async def operation() -> str:
                raise PermanentExecutionError("safety interlock")

            with self.assertRaisesRegex(
                PermanentExecutionError,
                "interlock",
            ):
                await service.execute(
                    task.task_id,
                    operation,
                    occurred_at=TRANSITION_AT,
                    correlation_id="service-failure",
                    logger=quiet_logger(),
                )
            self.assertEqual(
                service.get(task.task_id).status,
                TaskStatus.FAILED,
            )
            self.assertEqual(
                service.list_events(task.task_id)[-1].to_status,
                TaskStatus.FAILED,
            )


class ExecutorTests(unittest.IsolatedAsyncioTestCase):
    async def test_transient_failure_retries_once(self) -> None:
        calls = 0
        sleeps: list[float] = []

        async def operation() -> str:
            nonlocal calls
            calls += 1
            if calls == 1:
                raise TransientExecutionError("temporary")
            return "ok"

        async def fake_sleep(value: float) -> None:
            sleeps.append(value)

        result = await execute_with_retry(
            operation,
            task_id="task-001",
            correlation_id="executor-retry",
            timeout_s=1,
            retry_limit=1,
            logger=quiet_logger(),
            sleep=fake_sleep,
        )
        self.assertEqual((result.status, result.attempts), ("completed", 2))
        self.assertEqual(sleeps, [0.05])

    async def test_timeout_is_terminal_result(self) -> None:
        async def operation() -> str:
            await asyncio.sleep(0.05)
            return "late"

        result = await execute_with_retry(
            operation,
            task_id="task-001",
            correlation_id="executor-timeout",
            timeout_s=0.001,
            retry_limit=0,
            logger=quiet_logger(),
        )
        self.assertEqual(result.status, "timed_out")

    async def test_permanent_error_is_not_retried(self) -> None:
        async def operation() -> str:
            raise PermanentExecutionError("safety interlock")

        with self.assertRaisesRegex(PermanentExecutionError, "interlock"):
            await execute_with_retry(
                operation,
                task_id="task-001",
                correlation_id="executor-permanent",
                timeout_s=1,
                retry_limit=3,
                logger=quiet_logger(),
            )


class CLITests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = TemporaryDirectory()
        self.state = Path(self.temporary.name) / "state.json"

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def invoke(self, *arguments: str) -> tuple[int, dict[str, object]]:
        output = StringIO()
        argv = ["--state-file", str(self.state), *arguments]
        with redirect_stdout(output):
            exit_code = main(argv)
        return exit_code, json.loads(output.getvalue())

    def create_fixed(self) -> tuple[int, dict[str, object]]:
        return self.invoke(
            "create",
            "--task-id",
            "00000000-0000-0000-0000-000000000001",
            "--workstation",
            "ws-01",
            "--created-at",
            "2026-08-01T09:00:00+00:00",
            "--deadline",
            "2026-08-01T10:00:00+00:00",
            "--retry-limit",
            "1",
        )

    def test_cli_create(self) -> None:
        exit_code, payload = self.create_fixed()
        self.assertEqual(exit_code, 0)
        self.assertEqual(payload["task"]["status"], "pending")

    def test_cli_get(self) -> None:
        self.create_fixed()
        exit_code, payload = self.invoke(
            "get",
            "--task-id",
            "00000000-0000-0000-0000-000000000001",
        )
        self.assertEqual(exit_code, 0)
        self.assertEqual(payload["task"]["workstation_id"], "ws-01")

    def test_cli_cancel(self) -> None:
        self.create_fixed()
        exit_code, payload = self.invoke(
            "cancel",
            "--task-id",
            "00000000-0000-0000-0000-000000000001",
            "--occurred-at",
            "2026-08-01T09:05:00+00:00",
        )
        self.assertEqual(exit_code, 0)
        self.assertEqual(payload["task"]["status"], "cancelled")
        self.assertEqual(payload["event"]["from_status"], "pending")
        self.assertEqual(payload["event"]["to_status"], "cancelled")

    def test_cli_events(self) -> None:
        self.create_fixed()
        self.invoke(
            "cancel",
            "--task-id",
            "00000000-0000-0000-0000-000000000001",
            "--occurred-at",
            "2026-08-01T09:05:00+00:00",
        )
        exit_code, payload = self.invoke(
            "events",
            "--task-id",
            "00000000-0000-0000-0000-000000000001",
        )
        self.assertEqual(exit_code, 0)
        self.assertEqual(
            [
                (event["from_status"], event["to_status"])
                for event in payload["events"]
            ],
            [("pending", "cancelled")],
        )

    def test_cli_missing_argument_returns_two(self) -> None:
        exit_code, payload = self.invoke("get")
        self.assertEqual(exit_code, 2)
        self.assertEqual(payload["error"]["code"], "INVALID_INPUT")

    def test_cli_malformed_uuid_returns_two(self) -> None:
        exit_code, payload = self.invoke("get", "--task-id", "bad")
        self.assertEqual(exit_code, 2)
        self.assertEqual(payload["error"]["code"], "INVALID_INPUT")

    def test_cli_missing_task_returns_four(self) -> None:
        exit_code, payload = self.invoke(
            "get",
            "--task-id",
            "00000000-0000-0000-0000-000000000099",
        )
        self.assertEqual(exit_code, 4)
        self.assertEqual(payload["error"]["code"], "TASK_NOT_FOUND")

    def test_cli_duplicate_returns_three(self) -> None:
        self.create_fixed()
        exit_code, payload = self.create_fixed()
        self.assertEqual(exit_code, 3)
        self.assertEqual(payload["error"]["code"], "CONFLICT")

    def test_cli_demo_integrates_executor(self) -> None:
        exit_code, payload = self.invoke("demo")
        self.assertEqual(exit_code, 0)
        self.assertEqual(payload["demo"]["attempts"], 2)
        self.assertEqual(payload["demo"]["completed_status"], "completed")
        self.assertEqual(payload["demo"]["cancelled_status"], "cancelled")
        self.assertEqual(payload["demo"]["success_event_count"], 3)

    def test_state_file_is_valid_json(self) -> None:
        self.create_fixed()
        data = json.loads(self.state.read_text(encoding="utf-8"))
        self.assertIn("tasks", data)
        self.assertIn("events", data)