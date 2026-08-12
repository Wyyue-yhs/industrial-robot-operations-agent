import asyncio


async def identify() -> str:
    # - `await asyncio.sleep(0)`：**让位零秒**。
    # `sleep(0)` 的效果：当前协程让出控制权，排到事件循环就绪队列末尾，
    # 让其他 Task 有机会跑，然后自己很快被恢复。
    # 它不是"等 0 秒"，是"**让出一次调度**"（单元 9 会强调它只用于让位，不作为业务等待）。
    # - `return "task-201"`：协程的"返回值"，由 await 方接收。
    await asyncio.sleep(0)
    return "task-201"



async def run_identify() -> str:
    # `asyncio.create_task(identify(), name="identify")`：
    # **把 coroutine 包装成 Task 并启动调度**。
    # 为什么用 create_task 而不是直接 await？
    # `await identify()` 是"顺序等待"；
    # `create_task` 是"**后台启动**，稍后 await 拿结果"
    #
    task = asyncio.create_task(identify(), name="identify")
    # `return await task`：**等待 Task 完成并取结果**。
    # 这里由于只有一个任务，效果和直接 await 一样，但语义不同：
    # create_task 让你**先拿到句柄、再决定何时等**。
    return await task


async def observe_states() -> tuple[bool, bool, str]:
    #`gate = asyncio.Event()`：**事件闸门**
    gate = asyncio.Event()
    # operation 会 `await gate.wait()` 挂起，等别人 `gate.set()`。
    async def operation() -> str:
        await gate.wait()
        return "done"
    # 启动 operation——此时它跑到 `await gate.wait()` 挂起。
    task = asyncio.create_task(operation())
    #**关键测量点 1**：此时 task 挂起在 wait 上，
    # 没完成 → `done()` 应为 False（实测确认）。
    before = task.done()
    # **打开闸门**。这里是最容易想错的点：`set()`
    # 只是**唤醒等待者（把它登记进就绪队列）**，
    # **不会打断当前正在运行的协程**（main）——operation 并不会立刻恢复执行。
    gate.set()
    # `result = await task`：main 在这里让位，事件循环才第一次调度 operation。
    # 它跑到 `await gate.wait()` 时发现——**门已经开了**，于是**不挂起、直接通过**，返回 `"done"`。
    result = await task
    # False，true，done
    return before, task.done(), result




