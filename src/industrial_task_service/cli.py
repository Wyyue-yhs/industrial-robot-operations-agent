# src/industrial_task_service/cli.py
import argparse
import asyncio
from collections.abc import Sequence
from datetime import datetime, timedelta, timezone
import json
import logging
from pathlib import Path
from uuid import UUID

from .application import TaskService
from .domain import event_to_dict, task_to_dict
from .errors import (
    DuplicateTask,
    RepositoryFailure,
    TaskConflict,
    TaskNotFound,
)
from .executor import TransientExecutionError
from .file_repository import JsonStateRepository


class CLIUsageError(ValueError):
    """命令行输入无法解析时抛出，由 main 统一翻译成 INVALID_INPUT。"""


class JsonArgumentParser(argparse.ArgumentParser):
    """改造 argparse：参数错误不 print+SystemExit，而是抛 CLIUsageError。

    这样用法错误也能走 JSON 输出契约（main 捕获后 _fail）。
    """

    def error(self, message: str) -> None:
        #  : 抛 CLIUsageError(message)，不要调 super().error（那会 print + SystemExit(2)）
        raise CLIUsageError(message)


def build_parser() -> argparse.ArgumentParser:
    """注册 5 个子命令：create / get / cancel / events / demo。"""
    parser = JsonArgumentParser(prog="industrial-task")
    parser.add_argument("--state-file", default=".local/week01-state.json")
    #  : ① 顶层 --state-file，默认 ".local/week01-state.json"
    #  : ② add_subparsers(dest="command", required=True)
    commands = parser.add_subparsers(dest="command", required=True)
    #  : ③ create：--workstation(必填) / --deadline / --created-at
    #        / --retry-limit(type=int, 默认 0) / --task-id
    create_parser = commands.add_parser("create")
    create_parser.add_argument("--workstation", required=True)
    create_parser.add_argument("--deadline")
    create_parser.add_argument("--created-at")
    create_parser.add_argument("--retry-limit", type=int,default=0)
    create_parser.add_argument("--task-id")
    #  : ④ get 和 events 共用 --task-id(必填) —— 可用 for 循环注册两个
    list_parser=["get","events"]
    for item in list_parser:
        add_parser = commands.add_parser(item)
        add_parser.add_argument("--task-id", required=True)

    #  : ⑤ cancel：--task-id(必填) + --occurred-at
    cancel_parser = commands.add_parser("cancel")
    cancel_parser.add_argument("--task-id", required=True)
    cancel_parser.add_argument("--occurred-at")
    #  : ⑥ demo：无参数
    demo_parser = commands.add_parser("demo")
    return parser


def _emit(payload: dict[str, object]) -> None:
    """输出契约：stdout 只打印一行紧凑 JSON。"""
    #  : json.dumps(payload, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + print
    json_dumps = json.dumps(payload, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    print(json_dumps)

def _fail(code: str, message: str, exit_code: int) -> int:
    """输出错误 JSON 并返回退出码（供 main return）。"""
    #  : 先 _emit({"error": {"code": ..., "message": ...}, "ok": False})，再 return exit_code
    payload={"error":
                 {"code": code, "message": message},
             "ok": False
             }

    _emit(payload)
    return exit_code



def _uuid(raw: str) -> UUID:
    """把字符串转 UUID；失败转 CLIUsageError（用法错误，不是崩溃）。"""
    #  : try: return UUID(raw)
    #       except ValueError → raise CLIUsageError("task-id must be a UUID") from exc
    try:
        return UUID(raw)
    except ValueError as exc:
        raise CLIUsageError("task-id must be a UUID") from exc


def _datetime(raw: str) -> datetime:
    """把 ISO 8601 字符串转 datetime；Z 后缀要处理；失败转 CLIUsageError。"""
    #  : ① raw 以 "Z" 结尾 → 先换成 "+00:00"（fromisoformat 不认识 Z）
    #  : ② datetime.fromisoformat(...)；失败 → CLIUsageError("time must be ISO 8601")
    try:
        return datetime.fromisoformat(raw)
    except ValueError as exc:
        raise CLIUsageError("time must be ISO 8601") from exc


def main(argv: Sequence[str] | None = None) -> int:
    """CLI 入口：解析 → 组装依赖 → 分发 → 统一异常映射 → 返回退出码。"""
    #  : ① 解析：try/except CLIUsageError → _fail("INVALID_INPUT", str(exc), 2)
    try:
        args = build_parser().parse_args(argv)

    except CLIUsageError as exc:
        return _fail("INVALID_INPUT", str(exc), 2)



    #  : ② 组装依赖：JsonStateRepository(Path(args.state_file)) → TaskService(repository)
    repository = JsonStateRepository(Path(args.state_file))
    service = TaskService(repository)
    #  : ③ create 分支：_uuid/_datetime 转换；created_at 缺省 now(utc)；
    #        deadline 缺省 created_at + 1h → service.create_task(...)
    #        → _emit({"ok": True, "task": task_to_dict(task)}) → return 0
    try:
        if args.command == "create":
            created_at = _datetime(args.created_at) if args.created_at else datetime.now(timezone.utc)
            deadline = _datetime(args.deadline) if args.deadline else created_at + timedelta(hours=1)
            create_task = service.create_task(workstation_id=args.workstation,
                                              task_id=_uuid(args.task_id) if args.task_id else None,
                                              created_at=created_at,
                                              deadline=deadline,
                                              retry_limit=args.retry_limit,
                                              )
            _emit({"ok": True, "task": task_to_dict(create_task)})
            return 0
        #  : ④ get 分支：_uuid → service.get → _emit task → return 0
        if args.command == "get":
            #  : _uuid → service.get → _emit task → return 0
            task = service.get(task_id=_uuid(args.task_id))
            _emit({"ok": True, "task": task_to_dict(task)})
            return 0
        #  : ⑤ cancel 分支：_uuid → service.cancel_task（occurred_at 缺省 now）
        #         ⚠️ 单独 except ValueError → _fail("CONFLICT", str(exc), 3)
        #         → _emit({"event": ..., "task": ..., "ok": True}) → return 0
        if args.command == "cancel":
            try:
                #  : _uuid + occurred_at → service.cancel_task → _emit → return 0
                task_id=_uuid(args.task_id)
                occurred_at = (
                    _datetime(args.occurred_at)
                    if args.occurred_at
                    else datetime.now(timezone.utc)
                )
                InspectionTask, TaskEvent = service.cancel_task(task_id,occurred_at)
                _emit({"event":event_to_dict(TaskEvent), "task": task_to_dict(InspectionTask), "ok": True})
                return 0
            except ValueError as exc:
                # ⚠️ 只在这里单独 catch：TaskConflict 是 ValueError 子类 → 归 CONFLICT/3
                return _fail("CONFLICT", str(exc), 3)

        #  : ⑥ events 分支：service.list_events → _emit({"events": [...], "ok": True, "task_id": ...}) → return 0
        if args.command == "events":
            #  : _uuid → service.list_events → _emit → return 0
            task_id = _uuid(args.task_id)
            events = service.list_events(task_id)
            _emit({"events": [event_to_dict(e) for e in events], "ok": True, "task_id": str(task_id)})
            return 0

        #  : ⑦ demo 分支：Fake operation（第 1 次抛 TransientExecutionError、第 2 次成功）
        #         + no_wait sleep（不真实等待）→ asyncio.run(service.execute(...))
        #         → 再 create+cancel 一条取消链路 → _emit 演示统计 → return 0
        if args.command == "demo":
            calls = 0

            async def fake_operation() -> str:
                nonlocal calls
                calls += 1
                #  : 第 1 次调用 raise TransientExecutionError("temporary")，
                #       第 2 次返回 "inspection-ok"（演示 execute 的重试）
                if calls == 1:
                    raise TransientExecutionError("temporary")
                return "inspection-ok"

            async def no_wait(_: float) -> None:
                return None  # 不真实等待（测试纪律）

            logger = logging.Logger("week01-demo")
            logger.addHandler(logging.NullHandler())

            created_at = datetime.now(timezone.utc)
            transition_at = created_at + timedelta(seconds=1)

            # ① 成功链路：create → execute（Fake 重试后成功）
            completed_input = service.create_task("ws-demo-success", created_at + timedelta(hours=1),
                                                  created_at, retry_limit=1)
            completed, result = asyncio.run(service.execute(
                completed_input.task_id, fake_operation,
                occurred_at=transition_at, correlation_id="week01-demo-success",
                logger=logger, sleep=no_wait,
            ))

            # ② 取消链路：create → cancel
            cancelled_input = service.create_task("ws-demo-cancel", created_at + timedelta(hours=1),
                                                  created_at, retry_limit=0)
            cancelled, _ = service.cancel_task(cancelled_input.task_id, transition_at)

            # ③ 输出演示统计（evidence 必须诚实：Fake）
            _emit({"ok": True, "demo": {
                "attempts": result.attempts,
                "completed_status": completed.status.value,
                "cancelled_status": cancelled.status.value,
                "success_event_count": len(service.list_events(completed.task_id)),
                "evidence": "fake-executor-local-json",
            }})
            return 0

        #  : ⑧ 统一异常映射（分发外层 try/except，顺序很重要）：
        #         CLIUsageError / 兜底 ValueError → INVALID_INPUT / 2
        #         DuplicateTask / TaskConflict → CONFLICT / 3
        #         TaskNotFound → TASK_NOT_FOUND / 4
        #         RepositoryFailure / OSError / json.JSONDecodeError → STATE_IO_ERROR / 1
        return _fail("INVALID_INPUT", "unsupported command", 2)   # 兜底
    except CLIUsageError as exc:
       return _fail("INVALID_INPUT", str(exc), 2)
    except DuplicateTask as exc:
        return _fail("CONFLICT", str(exc), 3)
    except TaskNotFound as exc:
        return _fail("TASK_NOT_FOUND", str(exc), 4)
    except TaskConflict as exc:
        return _fail("CONFLICT", str(exc), 3)
    except RepositoryFailure as exc:
        return _fail("STATE_IO_ERROR", str(exc), 1)
    except (OSError, json.JSONDecodeError) as exc:
        return _fail("STATE_IO_ERROR", str(exc), 1)
    except ValueError as exc:
        return _fail("INVALID_INPUT", str(exc), 2)




if __name__ == "__main__":
    raise SystemExit(main())
