

def new_completion() -> asyncio.Future[str]:
    # `asyncio.get_running_loop()`：**取当前运行的事件循环**。为什么必须 running？
    # `create_future` 需要一个 loop；在异步上下文之外调用会抛
    # `RuntimeError: no running event loop`（单元 3 踩过）。
    return asyncio.get_running_loop().create_future()




# 稳定领域异常
class OperationFailed(RuntimeError):
    pass


async def complete_from(
    completion: asyncio.Future[str],
    operation: object,
) -> None:
    try:
        # 执行 operation 并等结果。
        result = await operation()
    #     捕获 operation 的**任何业务异常**。
    #     注意：`asyncio.CancelledError` 在 Python 3.8+ 继承 `BaseException`，
    #     **不会被 `except Exception` 捕获**——取消单独走（困难案例）。
    except Exception:
        # **设置前检查**。为什么必须查？
        if not completion.done():
            # **转成稳定异常**——不把原始 ValueError 塞给提交者
            completion.set_exception(OperationFailed("operation failed"))
    else:
        if not completion.done():
            completion.set_result(result)




async def transfer_failure(
    completion: asyncio.Future[str],
    operation: object,
) -> None:
    try:
        # **内联写法**——先等结果，成功直接 set。和 `complete_from` 等价但更紧凑。
        completion.set_result(await operation())
    except asyncio.CancelledError:
        if not completion.done():
            completion.cancel()
        raise
    except Exception:
        if not completion.done():
            completion.set_exception(
                OperationFailed("operation failed")
            )