


async def consume_one(queue: asyncio.Queue[str]) -> str:
    # ：取出一个 item——**此刻 unfinished 计数 +1**。
    value = await queue.get()
    try:
        # 处理（这里模拟业务处理）。
        return value.upper()
    finally:
        # 无论成功失败都记账 -1
        queue.task_done()




async def drain_two() -> None:
    queue: asyncio.Queue[str] = asyncio.Queue()
    await queue.put("a")
    await queue.put("b")
    await consume_one(queue)
    await consume_one(queue)
    # **等 unfinished 归零返回**（实测正常返回）。
    # 为什么这里能返回？两次 get 对应两次 task_done，账目清。
    await queue.join()


async def consume_with_failure(queue: asyncio.Queue[object]) -> None:
    # 取 item，计数 +1。
    value = await queue.get()
    try:
        # **故意抛错**——模拟业务处理失败。
        raise RuntimeError(f"failed: {value}")
    finally:
        # **错误也记账**。实测确认
        queue.task_done()