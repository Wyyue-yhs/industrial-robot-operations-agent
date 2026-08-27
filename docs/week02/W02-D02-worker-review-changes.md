# W02-D02 Worker 代码审查修改记录

> 用途：复习本次 `AsyncTaskWorker` 审查中实际要求修改的内容。  
> 记录方式：每项都包含修改前、修改后、修改原因和对应验证。  
> 边界：本文记录软件协程取消，不代表真实机器人急停或物理安全回路。

## 1. Worker 不重复持有 operation 执行超时

### 修改前

Worker 在 `Application.execute()` 外层再次建立执行超时预算：

```python
_EXEC_TIMEOUT_S = 10

async with asyncio.timeout(_EXEC_TIMEOUT_S):
    result = await self._application.execute(
        task_id=task.task_id,
        operation=task.operation,
        occurred_at=self._clock(),
        correlation_id=task.correlation_id,
        logger=self._logger,
    )
```

### 修改后

Worker 只调用 W01 Application，不再建立第二层 operation 执行超时：

```python
result = await self._application.execute(
    task_id=task.task_id,
    operation=task.operation,
    occurred_at=self._clock(),
    correlation_id=task.correlation_id,
    logger=self._logger,
)
```

### 为什么这么修改

- W01 `Application.execute()` 和 Executor 已经拥有 operation 超时、重试和终态迁移。
- Worker 再加一层超时会产生两个预算，调用者难以判断是哪一层超时。
- Worker 的职责是 Queue、Task 所有权、取消和关闭，不复制 W01 执行策略。
- `_CLOSE_TIMEOUT_S` 仍可保留，因为它约束的是 Worker 关闭过程，不是 operation 执行。

## 2. 运行中取消不重复迁移领域状态

### 修改前

Worker 捕获运行中子 Task 的 `CancelledError` 后，再次调用 `cancel_task()`：

```python
except asyncio.CancelledError:
    self._application.cancel_task(
        task.task_id,
        occurred_at=self._clock(),
    )
    queued.completion.set_exception(WorkerOperationFailed())
    raise
```

### 修改后

Worker 只设置 completion 的取消结果，并继续传播 `CancelledError`：

```python
except asyncio.CancelledError:
    if not queued.completion.done():
        queued.completion.set_exception(
            WorkerOperationCancelledError()
        )
    raise
```

### 为什么这么修改

- 运行中取消时，Worker 先对 `execute-*` 子 Task 调用 `cancel()`。
- W01 `Application.execute()` 已捕获 `CancelledError`、保存 `CANCELLED` 领域终态，并重新抛出取消。
- Worker 再调用 `cancel_task()` 可能形成第二次 `CANCELLED -> CANCELLED` 状态迁移。
- 取消不是普通失败，completion 不应返回 `WorkerOperationFailed`。
- 裸 `raise` 必须保留，否则子 Task 的取消会被吞掉。

### 责任边界

| 场景 | Worker | Application |
|---|---|---|
| 排队中取消 | 跳过 operation，调用一次 `cancel_task()` | 保存 `CANCELLED` |
| 运行中取消 | 取消 `execute-*` 子 Task | `execute()` 保存 `CANCELLED` 并重新抛出 |

## 3. completion 使用明确的取消异常

### 修改前

```python
queued.completion.set_exception(WorkerOperationCancelledError)
```

或者将取消当作普通失败：

```python
queued.completion.set_exception(WorkerOperationFailed)
```

### 修改后

```python
queued.completion.set_exception(WorkerOperationCancelledError())
```

### 为什么这么修改

- completion 的结果要明确区分“取消”与“失败”。
- 使用异常实例 `Error()` 比传递异常类 `Error` 更明确，也方便未来携带稳定错误信息。
- 设置之前必须检查 `completion.done()`，避免对已完成或已取消的 Future 再次写入。

## 4. `start()` 区分首次启动、重复启动和 runner 异常结束

### 修改前

```python
if self._runner is None or self._runner.done():
    self._runner = asyncio.create_task(
        self._run_loop(),
        name="task-worker",
    )
    await asyncio.sleep(0)
    return

if self._runner.done():
    raise WorkerOperationCloseError("worker runner has stopped")
```

### 修改后

```python
if self._closed:
    raise WorkerOperationCloseError("worker is closed")

if self._runner is None:
    self._runner = asyncio.create_task(
        self._run_loop(),
        name="task-worker",
    )
    await asyncio.sleep(0)
    return

if self._runner.done():
    raise WorkerOperationCloseError("worker runner has stopped")

return
```

### 为什么这么修改

- `_runner is None` 表示尚未启动，可以创建 runner。
- runner 仍正常运行时，重复 `start()` 幂等返回，不得创建第二个消费者。
- `runner.done()` 但 Worker 未关闭，表示 runner 可能异常结束。此时静默重建会掩盖 Queue、completion 或计数器损坏。
- Worker 实例的生命周期是 `NEW -> RUNNING -> CLOSED`。程序可由上层 Supervisor 创建新 Worker，但不复活已关闭实例。

## 5. `close()` 先排空真实任务，再用 sentinel 结束 runner

### 修改前

```python
self._closed = True

if cancel_pending:
    for task_id in list(self._known):
        self.cancel(task_id)

await self._queue.put(None)
await self._runner
```

### 修改后

```python
if self._closed:
    return

self._closed = True

if self._runner is None:
    return

if cancel_pending:
    for task_id in list(self._known):
        self.cancel(task_id)

try:
    async with asyncio.timeout(_CLOSE_TIMEOUT_S):
        await self._queue.join()
        await self._queue.put(None)
        await self._runner
        self._runner = None
except TimeoutError as exc:
    self._runner.cancel()
    await asyncio.gather(self._runner, return_exceptions=True)
    raise WorkerOperationCloseError(
        "worker did not close within the timeout"
    ) from exc
```

### 为什么这么修改

- 先设置 `_closed = True`，避免关闭过程继续接收新任务。
- 未启动即关闭以及重复关闭都要安全返回。
- `queue.join()` 等待已提交的真实任务全部归还 `task_done()`。
- 只在真实任务归零后投递 sentinel，runner 不会提前丢下任务。
- 关闭超时时取消 runner，并用 `gather(return_exceptions=True)` 回收它，避免留下孤儿 Task。

## 6. sentinel 也要满足 `get()` / `task_done()` 计数合同

### 修改前

```python
item = await self._queue.get()

if item is None:
    break
```

并且 runner 曾经使用额外的提前退出条件：

```python
if self.is_closed and self.queue_size == 0:
    break
```

### 修改后

```python
item = await self._queue.get()

if item is None:
    self._queue.task_done()
    break
```

同时删除 `closed and queue empty` 的提前退出，runner 只由 sentinel 结束。

### 为什么这么修改

- 每一次 `queue.put()` 都会增加 unfinished-task 计数，sentinel 也不例外。
- 每一次成功 `queue.get()` 的路径都必须对应恰好一次 `task_done()`。
- 漏调会让 `join()` 永久等待；重复调用会抛出 `task_done() called too many times`。
- runner 提前退出后再投递 sentinel，sentinel 将无人消费。

## 7. 必须先取得 Queue 元素，再读取 `task_id`

### 修改前

```python
while True:
    task_id = item.item.task_id
    item = await self._queue.get()
```

### 修改后

```python
while True:
    item = await self._queue.get()

    if item is None:
        self._queue.task_done()
        break

    task_id = item.item.task_id
```

### 为什么这么修改

- 原代码在 `item` 赋值前访问它，runner 启动后立即抛出 `UnboundLocalError`。
- 即使先赋值，也必须先判断 sentinel，否则访问 `None.item` 会抛出 `AttributeError`。
- 正确顺序是“取元素 -> 判断 sentinel -> 解析业务项”。

## 8. 排队取消要容忍 completion 已被调用者取消

### 修改前

```python
if task_id in self._cancel_requested:
    item.completion.set_exception(
        WorkerOperationCancelledError()
    )
    del self._known[task_id]
    self._queue.task_done()
    continue
```

### 修改后

```python
if task_id in self._cancel_requested:
    try:
        if not item.completion.done():
            item.completion.set_exception(
                WorkerOperationCancelledError()
            )
    finally:
        self._known.pop(task_id, None)
        self._cancel_requested.discard(task_id)
        self._queue.task_done()
    continue
```

### 为什么这么修改

- 调用者可能先调用 `completion.cancel()`，此时 Future 已经 `done()`。
- 对已完成或已取消 Future 再调用 `set_exception()` 会触发 `InvalidStateError`。
- completion 是调用者的观察句柄，它被取消不能破坏 Worker 内部 Queue 计数。
- `finally` 保证无论 completion 状态如何，`_known`、`_cancel_requested` 和 `task_done()` 都得到清理。
- `pop(..., None)` 和 `discard()` 使清理幂等，避免二次清理抛出 `KeyError`。

## 9. 取消测试要消费每个 completion

### 修改前

```python
comps = [await w.submit(item) for item in items]
await w.close(cancel_pending=True)

# 只检查存活 Task，没有 await comps
```

### 修改后

```python
comps = [await w.submit(item) for item in items]
await w.close(cancel_pending=True)

for completion in comps:
    with self.assertRaises(WorkerOperationCancelledError):
        await completion
```

### 为什么这么修改

- 不读取 Future 的异常会产生 `Future exception was never retrieved`。
- 没有存活 Task 不等于每个调用者都收到了明确终态。
- 每个 `submit()` 返回的 completion 都必须被消费或有明确的 owner。

## 10. 运行中取消测试要对齐新的职责边界

### 修改前

```python
with self.assertRaises(WorkerOperationFailed):
    await completion

self.assertEqual(len(self.app.cancelled), 1)
```

### 修改后

```python
with self.assertRaises(WorkerOperationCancelledError):
    await completion

self.assertEqual(len(self.app.cancelled), 0)
```

### 为什么这么修改

- 取消不应该被断言为普通 Worker 失败。
- FakeApplication 的 `cancel_task()` 计数为 0，证明 Worker 没有重复写入运行中取消状态。
- 真实 W01 Application 的 `execute()` 会负责保存 `CANCELLED`；这需要在集成测试中证明，不能由简化 Fake 冒充真实证据。

## 11. 新增的生命周期、背压和健壮性测试

### 修改前

原测试可以证明 FIFO、两种取消和基本关闭，但没有直接证明：

- completion 被调用者取消后 runner 仍能处理后续任务。
- 重复 `start()` 不会创建第二个 runner。
- 未启动关闭和重复关闭是安全的。
- `maxsize=1` 时，队列满后的第三次提交真正等待。

### 修改后

新增以下测试：

```text
test_cancelled_completion_does_not_kill_runner
test_start_twice_has_one_runner
test_close_before_start_and_repeat_are_safe
test_submit_waits_when_queue_is_full
```

测试使用 `asyncio.Event` 建立明确的时序：

```text
running 任务设置 started
    -> 测试确认 Worker 已被占用
    -> queued 任务填满 maxsize=1 队列
    -> 第三次 submit 保持 pending
    -> release 解除阻塞
    -> 第三次 submit 才完成
```

### 为什么这么修改

- 仅配置 `Queue(maxsize=...)` 不能作为背压证据，必须证明 `await queue.put()` 在队列满时确实等待。
- `Event` 提供明确的 happens-before 关系，比用长 `sleep()` 猜测任务状态更可靠。
- 测试不仅检查被取消项，还提交后续项来证明 runner 未死亡。
- 关闭后枚举命名 Task，证明不存在 `task-worker` 或 `execute-*` 孤儿任务。

## 12. 当前验证结果

### W02-D02 定向测试

```text
Ran 15 tests
OK
```

同一套件连续运行 5 次，每次均为 `15/15 OK`，没有：

- `Future exception was never retrieved`
- `Task exception was never retrieved`
- pending/destroyed Worker Task 警告
- `InvalidStateError`
- `task_done() called too many times`

### W02-D01 基线

```text
Ran 10 tests
OK
```

### 全量回归

```text
Ran 84 tests
FAILED (failures=2)
```

尚存两项 W01 回归问题：

1. `workstation_id` 空白错误信息期望 `must not be blank`，实际为 `cannot be blank`。
2. Repository 缺失错误的 `__cause__` 不是期望的 `KeyError`。

因此，Worker 的取消、生命周期和背压 Gate 已通过；W02-D02 整体日终状态仍不能标记为全部通过。

