import asyncio


async def worker() -> None:
    # try ... finally：无论发生什么，finally 里的 print("cleanup") 都会执行——这是清理代码的保险箱。
    try:
        # worker：await asyncio.Event().wait() 等一盏永远不会亮的灯——它会无限挂起（故意造一个"卡死"的任务）。
        await asyncio.Event().wait()
    finally:
        print("cleanup")


async def main() -> None:
    # task = asyncio.create_task(worker())：提交任务。
    task = asyncio.create_task(worker())
    # await asyncio.sleep(0)：让位一次，确保 worker 已经真正开始运行（已挂在 wait 上）。
    await asyncio.sleep(0)
    # 请求取消。
    # task.cancel()：请求取消。
    # 注意它是"请求"——不会当场把 worker 杀掉，
    # 而是往 worker 内部投递一个 CancelledError 异常（在它的下一个挂起点生效）。
    task.cancel()
    try:
        # await task：worker 收到取消后，finally 先执行打印 cleanup，
        # 然后 CancelledError 继续传播，
        # 任务以"已取消"结束——于是 await task 抛出 CancelledError。
        await task
    except asyncio.CancelledError:
        print("cancelled propagated")

# except asyncio.CancelledError: print("cancelled propagated")：
# main 捕获，打印"取消已传播"。
asyncio.run(main())

print("middle")

import asyncio


async def worker(events: list[str]) -> None:
    # try ... finally：无论发生什么，finally 里的 print("cleanup") 都会执行——这是清理代码的保险箱。
    try:
        # worker：await asyncio.Event().wait() 等一盏永远不会亮的灯——它会无限挂起（故意造一个"卡死"的任务）。
        await asyncio.Event().wait()
    #     except asyncio.CancelledError: events.append("cancelled")：
    #     捕获取消，记录一条痕迹"cancelled"（比如打日志、标记状态）。
    except asyncio.CancelledError:
        events.append("cancelled")
        # raise：这是最关键的教训——捕获后必须把 CancelledError 重新抛出去。
        # 为什么？因为取消是一个"信号"：main 还在 await task 等着这个取消信号。
        # 如果你吞掉它，worker 会"假装正常结束"，
        # 而 main 的 await task 不会抛出 CancelledError，取消就静默失效了。
        raise   # ← 关键：重新抛出！
    # finally: events.append("cleanup")：无论如何都记录"cleanup"。
    finally:
        events.append("cleanup")


async def main() -> None:
    events: list[str] = []
    task = asyncio.create_task(worker(events))
    await asyncio.sleep(0)
    task.cancel()
    try:
        await task
    # except asyncio.CancelledError: pass：
    # main 这边选择把取消信号吞掉（这是 main 的权力——它是接收方，可以决定要不要处理；
    # 真正不该吞的是 worker 内部）。
    except asyncio.CancelledError:
        pass
    print(events)
# 输出 ['cancelled', 'cleanup']：
# except 先于 finally 执行（异常先过 except 块，再走 finally 收尾），顺序固定。

asyncio.run(main())


print("difficult")

import asyncio
import unittest


# cancellable(operation, cleanup)：一个通用包装器——operation 是真正要跑的工作，
# cleanup 是清理回调。它把"取消语义 + 清理"统一封装，任何任务都可以套上它。
async def cancellable(operation, cleanup) -> str:
    try:
        return await operation()
    # except asyncio.CancelledError: raise：收到取消信号时不私吞，
    # 原样抛回——这是本模块最重要的"正确姿势"。
    except asyncio.CancelledError:
        raise   # 保持取消语义：不吞掉
    # finally: cleanup()：无论 operation 是正常返回、抛业务异常、还是被取消，清理函数保证恰好执行一次。
    finally:
        cleanup()   # 无论成功、失败、被取消，清理只跑一次


class CancellationTest(unittest.IsolatedAsyncioTestCase):
    # 测试逻辑：operation 先 started.set()（告诉测试"我开始了"），
    # 然后 await blocker.wait() 等一盏永不亮的灯（挂死）；
    # running.cancel() 请求取消；assertRaises(asyncio.CancelledError)
    # 验证 await running 确实抛出了取消异常（证明取消没被吞掉、传播到了调用方）；
    # 最后断言 cleanups == ["done"]（证明 finally 清理恰好执行了一次）。
    # 实测：ok。
    async def test_cancel_is_propagated_and_cleanup_runs_once(self) -> None:
        started = asyncio.Event()
        blocker = asyncio.Event()
        cleanups: list[str] = []

        async def operation() -> str:
            # 测试逻辑：operation 先 started.set()（告诉测试"我开始了"），
            started.set()
            # 然后 await blocker.wait() 等一盏永不亮的灯（挂死）；
            await blocker.wait()
            return "unreachable"

        running = asyncio.create_task(
            cancellable(operation, lambda: cleanups.append("done"))
        )
        await started.wait()
        # running.cancel() 请求取消；assertRaises(asyncio.CancelledError)
        running.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await running
        self.assertEqual(cleanups, ["done"])


if __name__ == "__main__":
    unittest.main(verbosity=2)