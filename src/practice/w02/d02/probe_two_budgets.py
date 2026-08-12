"""两种预算对照：提交预算（进队等待上限） vs 执行预算（operation 运行上限）
简单：单次执行预算（等 operation 干完）
middle：完整 worker 循环（执行预算的典型写法，超时不拖垮 worker）
difficult：生产端进队预算 + 消费端执行预算，两种报错独立出现
"""
import asyncio

print("=" * 60)
print("简单段：执行预算 —— asyncio.timeout 包住 operation 的执行")
print("=" * 60)


async def slow_operation(name: str) -> str:
    await asyncio.sleep(1.0)          # 干活要 1 秒
    return f"{name} done"


async def run_with_exec_budget(coro, *, timeout_s: float) -> object:
    try:
        async with asyncio.timeout(timeout_s):   # 执行预算：只包执行
            return await coro
    except TimeoutError as exc:
        raise RuntimeError(f"operation timed out after {timeout_s}s") from exc


async def demo_exec_budget():
    try:
        result = await run_with_exec_budget(slow_operation("A"), timeout_s=0.3)
        print(f"    [main] 结果: {result}")
    except RuntimeError as e:
        print(f"    [main] 捕获: {e}")


asyncio.run(demo_exec_budget())

print()
print("=" * 60)
print("middle 段：worker 循环 —— 执行预算的典型写法")
print("=" * 60)


async def process(item: str) -> None:
    if item == "slow":
        await asyncio.sleep(1.0)      # 慢任务
    else:
        await asyncio.sleep(0.05)     # 快任务


async def worker(queue: asyncio.Queue[str], *, exec_timeout_s: float) -> None:
    while True:
        item = await queue.get()
        try:
            async with asyncio.timeout(exec_timeout_s):   # 执行预算：只包 process
                await process(item)
            print(f"    [worker] {item!r} 处理成功")
        except TimeoutError:
            print(f"    [worker] {item!r} 执行超时（{exec_timeout_s}s）—— 不拖垮 worker")
        finally:
            queue.task_done()         # 无论成败都要销账，否则 join 挂死


async def demo_worker():
    q: asyncio.Queue[str] = asyncio.Queue()
    for it in ["fast", "slow", "fast"]:
        await q.put(it)
    w = asyncio.create_task(worker(q, exec_timeout_s=0.3))
    await q.join()
    w.cancel()
    try:
        await w
    except asyncio.CancelledError:
        pass


asyncio.run(demo_worker())

print()
print("=" * 60)
print("difficult 段：两种预算并存 —— 报错信息各管各的")
print("=" * 60)


async def bounded_submit(
    queue: asyncio.Queue[object],
    item: object,
    *,
    timeout_s: float,
) -> None:
    if timeout_s <= 0:
        raise ValueError("timeout_s must be positive")
    try:
        async with asyncio.timeout(timeout_s):      # 进队预算：只包 put
            await queue.put(item)
    except TimeoutError as exc:
        raise RuntimeError("worker queue saturated") from exc


async def demo_system():
    q: asyncio.Queue[str] = asyncio.Queue(maxsize=1)
    w = asyncio.create_task(worker(q, exec_timeout_s=0.3))

    # 生产端：3 个任务，进队预算 0.5s
    for it in ["fast", "slow", "fast"]:
        try:
            await bounded_submit(q, it, timeout_s=0.5)
            print(f"    [producer] 提交 {it!r} 成功（进队预算内）")
        except RuntimeError as e:
            print(f"    [producer] 提交 {it!r} 失败：{e}")

    await q.join()
    w.cancel()
    try:
        await w
    except asyncio.CancelledError:
        pass


asyncio.run(demo_system())



# probe_submit_saturated.py —— 补充对照（只测进队预算）
async def main():
    q: asyncio.Queue[str] = asyncio.Queue(maxsize=1)
    await q.put("占位")                    # 塞满，且没有任何消费者
    try:
        await bounded_submit(q, "second", timeout_s=0.3)
    except RuntimeError as e:
        print(f"    [main] 进队预算触发：{e}")


