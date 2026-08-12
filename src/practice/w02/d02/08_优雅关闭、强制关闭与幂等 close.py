

class Lifecycle:
    def __init__(self) -> None:
        self.state = "new"

    def start(self) -> None:
        if self.state != "new":
            raise RuntimeError("cannot start")
        self.state = "open"


def begin_close(lifecycle: Lifecycle) -> bool:
    if lifecycle.state == "closed":
        return False
    if lifecycle.state == "closing":
        return False
    lifecycle.state = "closing"
    return True


async def wait_closed(
    worker_task: asyncio.Task[None] | None,
    *,
    timeout_s: float,
) -> None:
    # 没有主循环任务（未启动）直接返回。
    # 没启动过主循环，直接返回——**空对象防御**（Java 的 `null` 检查）。
    if worker_task is None:
        return
    try:
        #**给关闭设上限**——主循环必须在 timeout_s 内结束。
        # 给关闭设**上限**——这是执行预算（上次学的），等 worker 自己优雅结束。
        async with asyncio.timeout(timeout_s):
            await worker_task
    # **超时兜底**——此时 worker 可能卡在某个无法取消的 operation。
    # worker 没在期限内结束（可能卡在不可取消的 operation 上）→ 走兜底。
    except TimeoutError as exc:
        # 强制取消主循环。
        #
        worker_task.cancel()
        #**等待取消完成**，`return_exceptions=True` 防止 CancelledError 冒泡打断当前流程。
        # **安全等到取消完成**——这就是你问的行：等 worker 真正结束，
        # 且把 `CancelledError` 吞进列表，不让它砸到 `wait_closed` 自己。
        await asyncio.gather(worker_task, return_exceptions=True)
        # `raise RuntimeError("worker close timed out") from exc`：转成领域异常 + 保留因果链（实测 `cause=TimeoutError`）。
        # 转成**领域异常** + 保留因果链（实测 `cause=TimeoutError`）
        # ——排障时能从 `RuntimeError` 一路追到根因 `TimeoutError`。
        raise RuntimeError("worker close timed out") from exc