import asyncio

# `async def operation()`：定义协程函数。
# - `operation()`：只创建 coroutine，还没跑完。
# - `await operation()`：在当前事件循环推进它。

async def operation() -> str:
    return "inspection-ok"


async def main() -> None:

    print(await operation())


asyncio.run(main()) #inspection-ok

print("===middle===")
import asyncio

# operation协程
async def operation(started: asyncio.Event) -> str:
    started.set()
    await asyncio.sleep(0)
    return "done"
# 协程函数 operation 接收一个 asyncio.Event（事件信号对象）。
# started.set()：把信号灯点亮。任何在 started.wait() 上挂起的协程都会被唤醒。
# await asyncio.sleep(0)：哪怕睡 0 秒，也强制让出一次 CPU。这是让事件循环有机会切换到其他协程的关键——因为 sleep 是"可等待"的，await 它就会挂起。
# return "done"：最后返回结果。


# main协程
async def main() -> None:
    # asyncio.Event()：创建一个未点亮的信号灯。
    started = asyncio.Event()
    # `create_task(operation())`：并发调度并返回Task。

    task = asyncio.create_task(operation(started))
    await started.wait()
    print(task.done())
    print(await task)

# asyncio.Event()：创建一个未点亮的信号灯。
# asyncio.create_task(operation(started))：把协程包装成一个 Task 并提交给事件循环并发调度。调用返回后，operation 的代码立刻就要开始跑了（在事件循环下一次调度时），但它不会一口气跑完——所以它是"并发"的。
# await started.wait()：main 挂起，等信号灯亮。什么时候亮？operation 第一次被调度时执行 started.set() 就亮了，于是 main 被唤醒。
# print(task.done())：输出 False。为什么？因为此时 operation 执行到 await asyncio.sleep(0) 又让出了，还没走到 return，所以任务没完成。这就是 done() 的意义——查"任务跑完没有"。
# print(await task)：main 再次挂起等 Task 结束；sleep(0) 结束，operation 返回 "done"，main 拿到并打印 done。
#

# `asyncio.run(main())`：同步 CLI 的事件循环入口；已有事件循环内不能再次调用。
asyncio.run(main())
# False
# done
# 关键领悟：main 和 operation 是"你一下、我一下"地交替推进的，全程只有一个线程——这就是协作式并发。

print("===difficult===")
import asyncio
import unittest

# 一个"包装器"：接收一个协程函数，await 它并原样返回结果。注意这里 operation 是函数，调用 operation() 才得到协程对象。
async def run_operation(operation) -> str:
    return await operation()

# 继承 IsolatedAsyncioTestCase——unittest 官方对 asyncio 的支持：每个测试方法都会在独立的新事件循环里运行，测试之间互不污染。
class AsyncBoundaryTest(unittest.IsolatedAsyncioTestCase):
    # 测试方法本身是async def ，框架会负责运行它。
    async def test_coroutine_runs_only_when_awaited(self) -> None:
        calls: list[str] = []
        # 定义一个内部协程函数operation：一旦被执行，就往calls里追加"called"，
        # 然后返回 "ok"。calls 就是 "执行痕迹"的记录器。
        async def operation() -> str:
            calls.append("called")
            return "ok"


        coroutine = run_operation(operation)
        self.assertEqual(calls, [])
        # 这是整个模块最核心的断言：run_operation(operation)
        # 只是创建了协程对象（存到coroutine变量里），
        # 函数体一行都没执行——所以 calls还是空的[]。
        # 注意：代码里连一个await 都还没出现，所以什么都不该发生。


        self.assertEqual(await coroutine, "ok")
        # 断言：await coroutine一执行，整个链条才真正跑起来：run_operation → 调用operation() → 执行
        # calls.append("called") → 返回"ok"。
        # 断言：执行之后，calls变成了["called"]，证明函数体确实执行了。
        self.assertEqual(calls, ["called"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
# 标准测试入口：直接运行本文件时执行测试，verbosity=2 表示打印每个测试用例的详细信息。
#
# 大白话：这个测试就像在"抓现行"——先证明"没 await 之前什么都没发生"，再证明"await 之后一切都发生了"。它把第一部分的"惰性"知识点变成了一条铁律测试，以后谁改坏了这个特性，测试立刻红。


import asyncio

async def operation(started: asyncio.Event) -> str:
    print("op: 开始执行")
    started.set()
    await asyncio.sleep(0)
    print("op: 即将返回")
    return "done"

async def main() -> None:
    print("main: 第 1 行")
    started = asyncio.Event()
    print("main: 第 2 行，create_task 之前")
    task = asyncio.create_task(operation(started))
    print("main: 第 3 行，create_task 之后——operation 开始跑了吗？")
    await started.wait()
    print("main: wait 被唤醒")
    print(task.done())
    print(await task)

asyncio.run(main())


# main: 第 1 行
# main: 第 2 行，create_task 之前
# main: 第 3 行，create_task 之后——operation 开始跑了吗？   ← 关键！这里 op 还没跑
# op: 开始执行                                          ← main 让位后 op 才开始
# main: wait 被唤醒  ← 先打印！
# False
# op: 即将返回 ← 后打印！
# done

async def f():
    print("我执行了吗？")

f()          # 什么都不会打印！
