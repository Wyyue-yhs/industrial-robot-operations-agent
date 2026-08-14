

@dataclass
class ShutdownState:
    accepting: bool = True
    closed: bool = False

    def begin(self) -> None:
        self.accepting = False


async def shutdown(worker: object, state: ShutdownState) -> None:

    state.begin()
    # 为什么 await？**必须等排空完成**
    await worker.close()
    state.closed = True



async def bounded_shutdown(
    worker: object, state: ShutdownState, timeout_s: float
) -> None:
    state.begin()
    try:
        # **关闭超时上限**（D02 单元 8 的 wait_closed 同款）。
        async with asyncio.timeout(timeout_s):
            # 排空——超时则抛 TimeoutError。
            await worker.close()
    finally:
        # **无论成败，状态落地**——实测超时后 closed=True（finally 保证）
        state.closed = True


