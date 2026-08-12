"""补充对照：只测提交预算 —— queue 满且无消费者时，bounded_submit 报什么错"""
import asyncio


async def bounded_submit(
    queue: asyncio.Queue[object],
    item: object,
    *,
    timeout_s: float,
) -> None:
    if timeout_s <= 0:
        raise ValueError("timeout_s must be positive")
    try:
        async with asyncio.timeout(timeout_s):
            await queue.put(item)
    except TimeoutError as exc:
        raise RuntimeError("worker queue saturated") from exc


async def main():
    q: asyncio.Queue[str] = asyncio.Queue(maxsize=1)
    await q.put("占位")                       # 塞满，且没有任何消费者
    print("    [main] 队列已满、无人消费，开始提交……")
    try:
        await bounded_submit(q, "second", timeout_s=0.3)
        print("    [main] 提交成功（意外！）")
    except RuntimeError as e:
        print(f"    [main] 进队预算触发：{e}")
    except ValueError as e:
        print(f"    [main] ValueError: {e}")


asyncio.run(main())
