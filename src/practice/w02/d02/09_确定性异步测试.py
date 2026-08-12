class AsyncExampleTest(unittest.IsolatedAsyncioTestCase):
    async def test_event(self) -> None:
        event = asyncio.Event()
        # 直接置位。
        event.set()
        #`await asyncio.wait_for(event.wait(), 0.1)`：**等待 + 短超时**。
        # 为什么包 wait_for？`await event.wait()`
        # 若事件没 set 会**永久挂起**；`wait_for(..., 0.1)` 保证测试最多卡 0.1 秒就抛 TimeoutError
        # ——**防挂死是异步测试的第一纪律**。
        self.assertTrue(await asyncio.wait_for(event.wait(), 0.1))




async def blocked_operation(
    started: asyncio.Event, release: asyncio.Event
) -> str:
    # 第一步就报告"我进来了"
    started.set()
    # **等待放行**——operation 被测试"闸住"，停在可控点。
    await release.wait()
    return "ok"






async def assert_completes(
    awaitable: object, timeout_s: float = 0.5
) -> object:
    try:
        #等待完成，超时抛 TimeoutError。
        return await asyncio.wait_for(awaitable, timeout_s)
    # 超时分支。
    except TimeoutError as exc:
        #**枚举存活 Task 的名字**——诊断数据。
        live = sorted(task.get_name() for task in asyncio.all_tasks())
        raise AssertionError(f"timed out; live={live}") from exc