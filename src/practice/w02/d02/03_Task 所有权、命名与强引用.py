

class TaskOwner:
    def __init__(self) -> None:
        # `self.task: asyncio.Task[None] | None = None`：
        # **强引用字段**，初始 None。
        # 为什么必须持有？
        # create_task 后如果不存引用，Task 可能被 GC 回收（弱引用消失），
        # 生命周期和异常都无法审计——**"创建后丢弃引用"是教程常见错误**。
        self.task: asyncio.Task[None] | None = None
    # 实测：第二次 `start()` 抛 `RuntimeError: already started`。
    # 为什么防重？两个 `task-worker` 并存 = 两个主循环 = 队列被抢着消费，灾难。
    def start(self) -> None:
        # ：**幂等/防重启动**
        if self.task is not None:
            raise RuntimeError("already started")
        # 创建 + **命名** + **赋值**三合一。
        # `name="task-worker"` 是组件内约定的名字（单元 10 的泄漏检查就按这个前缀过滤）。
        self.task = asyncio.create_task(self._run(), name="task-worker")
    # 主循环的占位实现（永远等一个不会 set 的 Event——模拟"一直运行"的后台任务）。
    async def _run(self) -> None:
        # # asyncio.Event()：创建一个未点亮的信号灯。
        await asyncio.Event().wait()


async def stop_owned(task: asyncio.Task[object] | None) -> None:
    # **早退**——没有任务或已完成就不用停。
    # 为什么检查 done？
    # 已完成的任务 cancel 无效（还可能在 done callback 里），直接返回。
    if task is None or task.done():
        return
    # 请求取消**。关键认知：cancel() 只是"**请求**"，
    # 不是立即杀死
    # ——coroutine 下次到 await 点时收到 `CancelledError`
    # （Java 对照：`Future.cancel(true)` 只是发起线程中断请求）。
    task.cancel()
    try:
        # **等待取消完成**。
        # 为什么必须 await？
        # 取消不是瞬时的——coroutine 要跑到下一个 await 点、执行 finally、才真正结束。
        # 不 await 就返回，cleanup 可能还没跑完（教程常见错误第 3 条）。
        await task
    #     **吞掉取消**。为什么这里可以吞？**这是"所有者等待自己主动取消的子 Task"的窄边界**——
    #     取消是我们发起的，确认它结束即可；这不是"把业务错误吞了"
    except asyncio.CancelledError:
        pass


def named_live_tasks(prefixes: tuple[str, ...]) -> list[str]:
    # ：**当前正在跑的任务**。
    # 为什么要排除它？
    # `all_tasks()` 包含**所有**存活任务，
    # 包括调用者自己——不排除会把自己算进去（单元 10 的"不能断言集合为空"同理）。
    current = asyncio.current_task()
    return sorted(
        task.get_name()
        # **枚举全部存活任务**。
        for task in asyncio.all_tasks()
        # 排除自己。
        if task is not current
        # 只要**未完成**的（完成的不算"存活"）。
        and not task.done()
        # **按前缀过滤**——`("task-worker", "execute-")` 就能精确抓出本组件的任务。
        and task.get_name().startswith(prefixes)
    )