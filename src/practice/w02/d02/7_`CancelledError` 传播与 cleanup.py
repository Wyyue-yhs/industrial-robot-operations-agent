
async def cancellable(gate: asyncio.Event) -> None:
    try:
        #
        await gate.wait()
    finally:
        gate.set()

async def cleanup_once(
    operation: object, cleanup: object
) -> str:
    try:
        return await operation()
    finally:
        await cleanup()







async def propagate_cancel(
    operation: object,
    on_cancel: object,
    cleanup: object,
) -> str:
    try:
        return await operation()
    # **取消时先记账（on_cancel 恰好 1 次，实测），再 raise 继续传播**。
    # 为什么不能吞？吞掉取消 = operation 假装没被取消 → 调用方等不到 CancelledError，取消"失效"。
    except asyncio.CancelledError:
        await on_cancel()
        raise
    finally:
        await cleanup()

