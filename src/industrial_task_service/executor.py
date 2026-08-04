# src/industrial_task_service/executor.py
import asyncio
import json
import logging
import math
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any


class TransientExecutionError(RuntimeError):
    """A temporary failure that may be retried within the fixed budget."""



class PermanentExecutionError(RuntimeError):
    """A deterministic failure that must be propagated without retry."""


@dataclass(frozen=True)
class ExecutionResult:
    status: str
    attempts: int
    value: str | None = None


def emit_event(
    logger: logging.Logger,
    *,
    event_type: str,
    task_id: str,
    correlation_id: str,
    attempt: int,
    **fields: Any,
) -> None:
    # [填空 1] 组装基础四字段的字典，再 update(fields)，
    #最后 logger.info(json.dumps(payload, ensure_ascii=False, sort_keys=True))
    payload = {
        "event_type": event_type,
        "task_id": task_id,
        "correlation_id": correlation_id,
        "attempt": attempt,
    }
    payload.update(fields)
    logger.info(json.dumps(payload, ensure_ascii=False, sort_keys=True))

async def execute_with_retry(
    operation: Callable[[], Awaitable[str]],
    *,
    task_id: str,
    correlation_id: str,
    timeout_s: float,
    retry_limit: int,
    logger: logging.Logger,
    sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    cleanup: Callable[[], None] = lambda: None,
    base_delay_s: float = 0.05,
) -> ExecutionResult:

    normalized_task_id = task_id.strip()
    normalized_correlation_id = correlation_id.strip()
    # [填空 2] 规整：task_id/correlation_id 去首尾空格后都不能为空，否则 ValueError
    if not normalized_task_id or not normalized_correlation_id:
        raise ValueError("task_id and correlation_id must not be blank")

    # [填空 3] 校验预算：timeout_s 有限且>0；retry_limit ∈ 0..3；base_delay_s 有限且>0，否则 ValueError
    if  not math.isfinite(timeout_s)or timeout_s<=0:
        raise ValueError("invalid execution budget")
    elif not math.isfinite(base_delay_s) or base_delay_s<=0:
        raise ValueError("unsupported base_delay_s")
    elif retry_limit not in range(4):
        raise ValueError("unsupported retry_limit")

    attempts = 0
    try:
        # [填空 4] async with asyncio.timeout(timeout_s):  包住整个 while 循环
        async with asyncio.timeout(timeout_s):
            while True:
                attempts += 1
                # [填空 5] emit attempt_started（带规整后的 id）
                emit_event(
                    logger,
                    event_type='attempt_started',
                    task_id=normalized_task_id,
                    correlation_id=normalized_correlation_id,
                    attempt=attempts,
                    )
                try:
                    value = await operation()
                except asyncio.CancelledError:
                    raise                       # 规则 6：内层不记录、不吞，交给外层
                except PermanentExecutionError as exc:
                    # [填空 6] emit permanent_failure（+error_type），然后 raise（规则 5）
                    emit_event(
                        logger,
                        event_type='permanent_failure',
                        task_id=normalized_task_id,
                        correlation_id=normalized_correlation_id,
                        attempt=attempts,
                        error_type=type(exc).__name__,
                    )
                    raise
                except TransientExecutionError as exc:
                    if attempts > retry_limit:  # 规则 3：预算耗尽判断（为什么是 > 而不是 >=？）
                        # [填空 7] emit retry_exhausted（+error_type），return ExecutionResult("retry_exhausted", attempts)
                        emit_event(
                            logger,
                            event_type='retry_exhausted',
                            task_id=normalized_task_id,
                            correlation_id=normalized_correlation_id,
                            attempt=attempts,
                            error_type=type(exc).__name__,
                        )
                        return ExecutionResult("retry_exhausted", attempts)
                    delay_s = base_delay_s * (2 ** (attempts - 1))   # 规则 2：退避公式
                    # [填空 8] emit retry_scheduled（+delay_s + error_type），然后 await sleep(delay_s)
                    emit_event(
                        logger,
                        event_type='retry_scheduled',
                        task_id=normalized_task_id,
                        correlation_id=normalized_correlation_id,
                        attempt=attempts,
                        delay_s=delay_s,
                        error_type="TransientExecutionError"
                    )
                    await sleep(delay_s)
                else:
                    # [填空 9] emit completed，return ExecutionResult("completed", attempts, value)
                    emit_event(
                        logger,
                        event_type='completed',
                        task_id=normalized_task_id,
                        correlation_id=normalized_correlation_id,
                        attempt=attempts,
                    )
                    return ExecutionResult("completed", attempts,value)
    except TimeoutError:
        # [填空 10] emit timed_out，return ExecutionResult("timed_out", attempts)（规则 4）
        emit_event(
            logger,
            event_type='timed_out',
            task_id=normalized_task_id,
            correlation_id=normalized_correlation_id,
            attempt=attempts,
        )
        return ExecutionResult("timed_out", attempts)
    except asyncio.CancelledError:
        # [填空 11] emit cancelled，然后 raise（规则 6：不能转成普通失败）
        emit_event(
            logger,
            event_type='cancelled',
            task_id=normalized_task_id,
            correlation_id=normalized_correlation_id,
            attempt=attempts,
        )
        raise
    finally:
        cleanup()                           # 恰好一次（不论成功/失败/超时/取消）
        # [填空 12] emit cleanup_completed
        emit_event(
            logger,
            event_type='cleanup_completed',
            task_id=normalized_task_id,
            correlation_id=normalized_correlation_id,
            attempt=attempts,
        )
