

def mark_queued_cancel(
    cancelled_ids: set[str], task_id: str
) -> bool:
    if task_id in cancelled_ids:
        return False
    cancelled_ids.add(task_id)
    return True



def cancel_running(
    running_id: str | None,
    running_task: asyncio.Task[str] | None,
    requested_id: str,
) -> bool:
    if running_id != requested_id or running_task is None:
        return False
    running_task.cancel()
    return True


async def cancel_and_wait(task: asyncio.Task[object]) -> None:
    # 请求取消。
    task.cancel()
    try:
        # 等取消完成。
        await task
    #     **正常取消**——Task 以 CancelledError 结束，确认完成返回。
    except asyncio.CancelledError:
        return
    # suppressed-抑制
    # **取消被吞了**——如果 operation 用 `except CancelledError:
    # return "ok"` 之类把取消"转化"成正常结果，Task 以成功结束而非 cancelled → 抛错。
    # 为什么必须检查？
    # **取消是契约**：操作方"合法转化取消"需要另一份明确契约，不能悄悄吞掉（否则 cancel() 永远"成功"但实际没停）。
    if not task.cancelled():
        raise RuntimeError("operation suppressed cancellation")
