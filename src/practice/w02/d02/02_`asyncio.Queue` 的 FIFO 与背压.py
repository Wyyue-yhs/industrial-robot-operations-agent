import asyncio


async def queue_order() -> list[str]:

    # `asyncio.Queue[str] = asyncio.Queue(maxsize=2)`：
    # 泛型标注 + 有界队列。`maxsize=2` 表示容量 2。
    # **注意 `maxsize=0` 表示无界**——不是容量 0（教程常见错误）。
    queue: asyncio.Queue[str] = asyncio.Queue(maxsize=2)
    # 入队。`put` 是**异步方法**（要 await）——队列满时会挂起等待。
    # 为什么 await？背压机制就在这里。
    await queue.put("a")
    await queue.put("b")
    # 出队。空队列时同样会挂起等有货。
    # 两个 put 两个 get：FIFO 保证 `["a", "b"]` 取出顺序（实测确认）。
    return [await queue.get(), await queue.get()]



async def demonstrate_backpressure() -> bool:
    # 容量 1 的队列。
    queue: asyncio.Queue[str] = asyncio.Queue(maxsize=1)
    # 塞满。
    await queue.put("first")
    # **把第二个 put 放进后台任务**——
    # 因为直接 `await queue.put("second")` 会挂起当前协程，演示就没法继续了；
    # 放进 Task 后当前协程可以继续观察它。
    blocked_put = asyncio.create_task(queue.put("second"))
    #**让位一次**，
    # 给 blocked_put 一个机会执行到挂起点（队列满 → 挂起）。
    # 为什么必须 sleep(0)？
    # create_task 只是"登记"了任务，还没跑；
    # 让位一次它才真正执行到 `put` 并挂起。
    await asyncio.sleep(0)
    # **背压测量**
    # ——如果 put 挂起了，任务没完成 → `done()` 为 False → `was_blocked=True`（实测确认）。
    was_blocked = not blocked_put.done()
    #`queue.get_nowait()` + `queue.task_done()`：
    # **非阻塞取走 first** + 标记完成
    queue.get_nowait()
    queue.task_done()
    #`await blocked_put`：队列腾出位置，被阻塞的 put 恢复完成。
    await blocked_put
    # 再取再标，
    queue.get_nowait()
    queue.task_done()
    # 单元 5 讲：join 等的是 unfinished 计数，get 一次必须 task_done 一次。
    await queue.join()
    return was_blocked

# **带超时的提交**。
# `*` 后面的参数必须按关键字传（D02-D01 单元 6 讲过 keyword-only）。
# **关键语义**：这是"**提交等待上限**"（进队预算），
# 不是 operation 执行超时（执行预算）
# ——**两种预算必须分开命名**，否则排障时分不清是"没排进队"还是"跑太慢"。
async def bounded_submit(
    queue: asyncio.Queue[object],
    item: object,
    *,
    timeout_s: float,
) -> None:
    #参数防御——超时必须是正数。
    if timeout_s <= 0:
        raise ValueError("timeout_s must be positive")
    try:
        # **超时上下文管理器**（Python 3.11+，实测本机可用）。
        async with asyncio.timeout(timeout_s):
            # 超过 `timeout_s` 秒没完成 → 抛 `TimeoutError`。
            await queue.put(item)
    except TimeoutError as exc:
        raise RuntimeError("worker queue saturated") from exc

# `run_with_exec_budget`（单次执行预算）
# `async with asyncio.timeout(timeout_s)`：**执行预算的开关**——和进队预算同一个工具，
# 但这一行包的是 `await coro`，也就是「等 operation 干完」。
async def run_with_exec_budget(coro, *, timeout_s: float) -> object:
    try:
        async with asyncio.timeout(timeout_s):   # 执行预算：只包执行
            return await coro
    except TimeoutError as exc:
        raise RuntimeError(f"operation timed out after {timeout_s}s") from exc


async def run_with_exec_budget2(abc, *, timeout_s: float) -> object:
    try:
        async with asyncio.timeout(timeout_s):
            return await abc
    except TimeoutError as exc:
      raise RuntimeError(f"operation timed out after {timeout_s}s") from exc


async def worker(queue, *, exec_timeout_s: float) -> None:
    while True:
        # 消费者永循环取任务。注意 get() 在预算外面——等任务不算执行时间。
        item = await queue.get()
        try:
            # 只包住 process(item)：执行预算的量程从「开始干活」到「干完」，不包括排队等活的时间。这是和进队预算最根本的分工。
            async with asyncio.timeout(exec_timeout_s):   # 执行预算：只包 process
                await process(item)
            print(f"    [worker] {item!r} 处理成功")
        except TimeoutError:
            print(f"    [worker] {item!r} 执行超时（{exec_timeout_s}s）—— 不拖垮 worker")
        #     成败都销账（昨天学的计数机制），否则 join() 永远挂起。
        finally:
            queue.task_done()         # 无论成败都要销账，否则 join 挂死


