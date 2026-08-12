"""背压（backpressure）本质教学：快生产者 vs 慢消费者。
有界队列如何把生产者「压」到消费者的速度，以及为什么不丢单。
"""
import asyncio
import time

_start = time.monotonic()


def log(msg: str) -> None:
    print(f"[{time.monotonic() - _start:5.2f}s] {msg}")


async def producer(q: asyncio.Queue, n: int, tag: str) -> None:
    for i in range(n):
        item = f"{tag}-{i}"
        t0 = time.monotonic()
        await q.put(item)                      # ← 关键行：可能挂起
        log(f"    生产者 放入 {item:<5}（await put 等了 {time.monotonic() - t0:.2f}s）")
        await asyncio.sleep(0.05)              # 生产间隔：很快
    log(f"    生产者 全部 {n} 个放完")


async def consumer(q: asyncio.Queue, n: int, delay: float) -> None:
    for i in range(n):
        item = await q.get()
        log(f"    消费者 取出 {item:<5}（队列剩 {q.qsize()}）")
        await asyncio.sleep(delay)             # 处理耗时：可能很慢
        q.task_done()
    log(f"    消费者 全部 {n} 个处理完")


async def scene_unbounded() -> None:
    """场景 A：无界队列（maxsize=0）—— 没有背压"""
    log("场景 A：无界队列 maxsize=0（生产者 0.05s/个，消费者 0.3s/个）")
    q = asyncio.Queue()                        # 默认无界
    p = asyncio.create_task(producer(q, 5, "A"))
    c = asyncio.create_task(consumer(q, 5, 0.3))
    await asyncio.gather(p, c)
    log(f"    结果：生产者全程 0 等待，5 个瞬间塞进队列 —— 队列无上限，想放多少放多少")
    print()


async def scene_bounded() -> None:
    """场景 B：有界队列（maxsize=2）—— 背压生效"""
    log("场景 B：有界队列 maxsize=2（同样的生产/消费速度）")
    q = asyncio.Queue(maxsize=2)
    p = asyncio.create_task(producer(q, 5, "B"))
    c = asyncio.create_task(consumer(q, 5, 0.3))
    await asyncio.gather(p, c)
    log(f"    结果：生产者被压到消费者的速度 —— await put 的等待时间就是「背压」")
    print()


async def scene_no_loss() -> None:
    """场景 C：不丢单的证据 —— 生产顺序 == 消费顺序，一个不少"""
    log("场景 C：不丢单证据（有界队列 maxsize=2，5 个 item 完整流转）")
    q = asyncio.Queue(maxsize=2)
    produced: list[str] = []

    async def fast_producer() -> None:
        for i in range(5):
            item = f"C-{i}"
            produced.append(item)
            await q.put(item)
        log("    生产者完成，produced = " + str(produced))

    async def slow_consumer() -> None:
        got: list[str] = []
        for _ in range(5):
            got.append(await q.get())
            await asyncio.sleep(0.3)
            q.task_done()
        log("    消费者完成，consumed = " + str(got))
        log(f"    顺序一致 = {produced == got}，一个都没丢（多出来的都在生产者手里排队等待放行）")

    await asyncio.gather(fast_producer(), slow_consumer())
    print()


async def scene_put_nowait() -> None:
    """场景 D：put_nowait 满时抛 QueueFull —— 「放不下就摔」对照"""
    log("场景 D：put_nowait（非等待版）在满队列时直接抛错")
    q = asyncio.Queue(maxsize=1)
    q.put_nowait("占位")
    try:
        q.put_nowait("第二个")
    except asyncio.QueueFull as e:
        log(f"    put_nowait 抛 asyncio.QueueFull —— 放不下就报错（不排队）")
        log("    对比 await put：会挂起等位，绝不报错、绝不丢单")


async def main() -> None:
    await scene_unbounded()
    await scene_bounded()
    await scene_no_loss()
    await scene_put_nowait()


asyncio.run(main())
