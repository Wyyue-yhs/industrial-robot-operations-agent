# W02-D02 技术英语及口语训练手册

> **主题**：`asyncio` Worker、Task 所有权、有界队列背压、排队/运行中取消、优雅关闭与无孤儿 Task  
> **适用背景**：Java 工程师向 Python 工程迁移；工业任务服务的 Week 2 第二天  
> **今日目标**：能够用英语说明 Worker 的所有权、背压、取消职责边界、关闭协议、测试证据和未验证范围。

---

## 0. 证据原则：先说真话，再说漂亮话

技术英语的目标不是让 Worker 听起来“生产级”，而是准确表达**设计决策、实际证据和限制**。

本日可如实描述的事实：

- W02-D02 Worker 套件实际运行 16 项测试，全部通过；
- 原 15 项 Worker 套件曾连续运行 5 次，每次均通过；
- W02-D01 标准库 Adapter 基线测试共 10 项，实际通过；
- 测试覆盖 FIFO、有界队列背压、completion 观察、排队/运行中取消、重复启动、关闭和无孤儿 Task；
- 真实 W01 Application 集成测试证明运行中取消的事件链为 `PENDING -> APPROVED -> RUNNING -> CANCELLED`；
- `RUNNING -> CANCELLED` 恰好出现一次；
- 关闭后没有名为 `task-worker` 或 `execute-*` 的存活 Worker-owned Task。

本日不能宣称已完成或证明的内容：

- 全量回归全部通过；当前 84 项中仍有 2 项既有 W01 失败；
- 内存 Queue 可以在进程重启后恢复任务；
- Python 软件取消已经让真实机器人安全停止；
- Worker 已是持久化、跨进程、多消费者或生产级调度器；
- 真实 PLC、机器人 SDK、ROS 2 Action 取消或物理急停已通过验证。

每一句技术结论后，都问自己：

> **What test, output, or artifact proves this?**

---

## 1. 今日训练目标与路线

完成本手册后，你应能够：

1. 用 12 个核心术语说明 W02-D02 Worker 的异步架构；
2. 区分 coroutine、Task、Future、runner 和 completion Future；
3. 解释有界 Queue 如何形成背压；
4. 解释排队取消与运行中取消的领域状态 owner；
5. 说明 `queue.join()`、sentinel、`await runner` 和无孤儿 Task 之间的关系；
6. 用 `Problem -> Decision -> Evidence -> Limitations -> Next Action` 做约 3 分钟技术说明；
7. 写一段证据真实、不夸大的英文开发日志。

建议顺序：

```text
术语 -> 五句核心表达 -> 取消职责边界 -> 关闭流程
-> 技术问答 -> 五段式口述 -> 英文开发日志
```

---

## 2. 核心技术术语

| 术语 | 中文 | 本日语境中的准确含义 | 可直接使用的句子 |
|---|---|---|---|
| task ownership | Task 所有权 | 创建 Task 的组件负责保存、取消、等待、回收和观察异常 | `The worker owns every child task it creates.` |
| bounded queue | 有界队列 | 使用 `maxsize` 限制等待执行的项目数 | `The worker uses a bounded queue instead of an unbounded queue.` |
| backpressure | 背压 | Queue 满时，`await put()` 让提交者等待空位，不静默丢弃 | `A bounded queue applies backpressure when it is full.` |
| completion future | 完成句柄 | `submit()` 返回给调用者的 Future，用于观察成功、失败或取消 | `The completion future makes the final outcome observable to the submitter.` |
| cancellation propagation | 取消传播 | `cancel()` 请求沿 `await` 调用链传播 `CancelledError` | `Running cancellation is propagated to Application.execute.` |
| queued cancellation | 排队取消 | 项目仍在 Queue 中，operation 从未开始 | `A queued cancellation does not invoke the operation.` |
| running cancellation | 运行中取消 | Worker 取消 `execute-*` 子 Task，Application 捕获取消并保存领域终态 | `The application records the running cancellation exactly once.` |
| graceful shutdown | 优雅关闭 | 拒绝新提交、排空队列、发送 sentinel、等待 runner 退出 | `Graceful shutdown drains the queue before stopping the runner.` |
| sentinel | 哨兵值/结束信号 | Queue 中表示“不再有业务项，runner 应退出”的特殊值 | `The sentinel tells the runner to exit its loop.` |
| drain the queue | 排空队列 | 等待每个已入队项目恰好调用一次 `task_done()` | `The worker drains the queue before it sends the sentinel.` |
| orphan task | 孤儿 Task | 由 Worker 创建但关闭后仍存活、无人等待或回收的 Task | `After close returns, no worker-owned task remains alive.` |
| blocking boundary | 阻塞边界 | 不允许同步阻塞操作卡住 Event Loop；必要时隔离到线程或 SDK 自身预算 | `Blocking calls must not block the event loop.` |

### 易混概念

- coroutine 是可暂停/恢复的执行逻辑；Task 是 Event Loop 中已被安排执行的 coroutine。
- Future 表示未来可观察的结果；completion Future 不等于底层 operation 本身。
- `task.cancel()` 只发出取消请求；`await task` 或 `await gather(...)` 才等待并回收 Task。
- `queue.put(None)` 只发出退出信号；`await runner` 才确认 runner 真正退出。
- 软件 cancellation 不等于 robot emergency stop。

---

## 3. 高价值句型：从短句到工程表达

### 3.1 五句核心表达

```text
The worker owns every child task it creates.

A bounded queue applies backpressure when it is full.

A queued cancellation does not invoke the operation.

During graceful shutdown, the worker first rejects new submissions
and drains the queue, then sends a sentinel and awaits the runner.

After close returns, no worker-owned task remains alive.
```

### 3.2 Worker 结构与职责

```text
The AsyncTaskWorker exposes four public operations: start, submit, cancel, and close.

Internally, it uses a runner loop and a child task to execute each item.

It delegates business execution to the Application instead of duplicating domain logic.

The worker manages queueing and task ownership, while the Application owns domain-state transitions.
```

`_run_loop` 和 `_execute_one` 是 internal methods，不应与四个 public operations 并列为公共 API。

### 3.3 背压与 FIFO

```text
An unbounded queue may consume too much memory and eventually cause an out-of-memory error.

I used a bounded queue to limit the number of queued items and apply backpressure.

When the queue is full, a new submission waits until capacity becomes available.

The single-consumer worker preserves FIFO ordering.
```

### 3.4 两种取消的职责边界

```text
A queued cancellation never invokes the operation.

For a queued item, the worker calls Application.cancel_task to record the domain cancellation.

For a running item, the worker cancels the execute child task.

CancelledError propagates into Application.execute through the await chain.

Application.execute records RUNNING to CANCELLED and re-raises CancelledError.

The worker then completes the submission with a cancellation outcome and cleans up its owned task.
```

最关键的简化表达：

```text
Queued cancellation is recorded by Worker.cancel through Application.cancel_task.

Running cancellation is recorded by Application.execute when it catches CancelledError.
```

### 3.5 `await runner` 的含义

```text
Sending the sentinel does not prove that the runner has stopped.

Awaiting the runner confirms that it has consumed the sentinel and exited its loop.

Awaiting the task also propagates any unexpected exception raised during shutdown.

After the runner has finished, the worker clears the old task reference.
```

Java 对照：

```text
task.cancel() is similar to sending an interruption request.

await task is conceptually similar to waiting for Future.get or Thread.join,
but it suspends the current coroutine instead of blocking the event-loop thread.
```

### 3.6 Evidence 与 Limitations

```text
I verified that all 16 Worker tests passed.

The original 15-test suite also passed five consecutive runs.

The 10 W02-D01 baseline tests passed.

The real Application integration test recorded RUNNING to CANCELLED exactly once.

The full regression still has two existing Week 1 failures, so I cannot claim that the whole repository passes.

The worker uses an in-memory queue, so queued items do not survive a process restart.

Software cancellation is not a robot emergency stop and does not prove that physical equipment has stopped safely.
```

---

## 4. 容易混淆的英语点

### 4.1 `await` 的英文表达

```text
Await suspends the current coroutine and gives control back to the event loop.

When the awaited object completes normally, the coroutine resumes after the await expression.

If the awaited object fails, its exception is raised at the await expression.

If the task is cancelled, CancelledError is raised at a cancellation point.
```

`await asyncio.sleep(1)` 表示暂停当前 coroutine，不表示 coroutine 永久结束。定时器完成后，Event Loop 会从 `await` 之后恢复执行。

### 4.2 今日出现过的表达修正

| 原表达 | 推荐表达 | 原因 |
|---|---|---|
| `an bounded queue` | `a bounded queue` | `bounded` 以辅音音素开头。 |
| `un bounded queue` | `unbounded queue` | `unbounded` 是一个完整单词。 |
| `conuseme too much memory` | `consume too much memory` | 拼写修正。 |
| `cause an out of memory` | `cause an out-of-memory error` | 需要明确的名词 `error`。 |
| `AsyncTaskWorker implement` | `AsyncTaskWorker implements` | 单数主语用第三人称单数。 |
| `decided to used` | `decided to use` | `to` 后用动词原形。 |
| `excute each item` | `execute each item` | 拼写修正。 |
| `darins the queue` | `drains the queue` | 拼写修正。 |
| `during the queue` | `preserves FIFO ordering` | 技术含义更准确。 |
| `does not completed operation logic` | `does not invoke the operation` | `does not` 后用原形；`invoke` 更符合技术语境。 |
| `the queue size is full` | `the queue is full` | “满”的是 Queue，不是 size。 |
| `no task remains` | `no worker-owned task remains alive` | 只承诺 Worker 所有的 Task 已退出。 |
| `software cancellation proves emergency stop` | `Software cancellation is not a robot emergency stop.` | 必须守住物理安全边界。 |
| `all project tests passed` | `All 16 Worker tests passed, but the full regression still has two failures.` | 不夸大证据。 |

### 4.3 一般现在时与过去时

描述系统当前行为时用一般现在时：

```text
The worker exposes four public operations.
The queue preserves FIFO ordering.
Application.execute records the cancellation.
```

描述已完成的一次验证时用过去时：

```text
All 16 Worker tests passed.
The integration test recorded one RUNNING-to-CANCELLED transition.
```

---

## 5. Problem -> Decision -> Evidence -> Limitations -> Next Action

### 5.1 口述提纲

| 段落 | 你要回答的问题 | 关键词 |
|---|---|---|
| Problem | 无界 Queue 和无所有权后台 Task 会带来什么问题？ | unbounded queue, memory, orphan task, inconsistent outcome |
| Decision | Worker 如何设计 Queue、Task、取消和关闭？ | bounded queue, ownership, propagation, sentinel |
| Evidence | 实际通过了哪些测试？ | 16 tests, five repeated runs, 10 baseline tests |
| Limitations | 哪些结论仍未证明？ | in-memory queue, process restart, physical stop, two failures |
| Next Action | 日终前还要留下什么证据？ | design docs, evidence file, AI record, regression record |

### 5.2 约 3 分钟参考说明

#### Problem

> In W02-D02, I needed an asynchronous worker for industrial tasks. An unbounded queue could consume too much memory under sustained load. Unowned background tasks could also continue running after cancellation or shutdown, which would make task outcomes inconsistent and difficult to audit.

#### Decision

> I implemented a single-consumer AsyncTaskWorker with a bounded FIFO queue. The worker owns the runner and every execute child task it creates. When the queue is full, submit waits until capacity becomes available, which applies backpressure instead of silently dropping work. Submit returns a completion future so that the caller can observe success, failure, or cancellation.

> I separated queued cancellation from running cancellation. A queued cancellation never invokes the operation, and the worker calls Application.cancel_task to record the domain outcome. For a running item, the worker cancels the execute child task. CancelledError propagates into Application.execute, which records RUNNING to CANCELLED exactly once and then re-raises the cancellation.

> During graceful shutdown, the worker first rejects new submissions and waits for queued work to finish. It then sends a sentinel and awaits the runner. Awaiting the runner confirms that the background loop has actually exited and also exposes any unexpected shutdown exception.

#### Evidence

> I verified that all 16 Worker tests passed. The original 15-test suite also passed five consecutive runs. The tests covered FIFO ordering, bounded-queue backpressure, completion handling, queued and running cancellation, repeated start, close-before-start, repeated close, graceful shutdown, and orphan-task detection. A real Application integration test confirmed a single RUNNING-to-CANCELLED transition. The 10 W02-D01 baseline tests also passed.

#### Limitations

> The worker uses an in-memory queue, so queued items do not survive a process restart. It is a single-process, single-consumer design rather than a persistent production scheduler. The full repository regression still has two existing Week 1 failures, so I cannot claim that the whole repository passes. Software cancellation is not a robot emergency stop and does not prove that physical equipment has stopped safely.

#### Next Action

> My next action is to complete the Worker lifecycle and cancellation-boundary documents, save the test output as evidence, record the AI-assisted review, and keep the two remaining regression failures visible instead of reporting a false green result.

### 5.3 30 秒极简版

> I implemented a single-consumer AsyncTaskWorker with a bounded FIFO queue and explicit task ownership. A full queue applies backpressure, queued cancellation skips the operation, and running cancellation propagates into Application.execute. Graceful shutdown drains the queue, sends a sentinel, and awaits the runner. All 16 Worker tests passed, but the in-memory queue cannot survive a process restart and software cancellation is not a robot emergency stop.

---

## 6. 技术问答练习

### Q1. What does task ownership mean?

> Task ownership means that the component creating a task keeps a strong reference to it and is responsible for cancellation, waiting, exception observation, and cleanup.

### Q2. How does a bounded queue apply backpressure?

> When the queue reaches its maximum size, await queue.put suspends the submitting coroutine until capacity becomes available. The worker does not silently drop the item.

### Q3. What is the difference between a task and a completion future?

> The execute task runs the work inside the event loop. The completion future is the result handle returned to the submitter. It makes the final outcome observable without giving the submitter ownership of the internal execute task.

### Q4. What happens during queued cancellation?

> The item has not started executing. The worker records the cancellation through Application.cancel_task, marks the completion with a cancellation outcome if it is still pending, and skips the operation.

### Q5. What happens during running cancellation?

> Worker.cancel cancels the execute child task. CancelledError propagates through the await chain into Application.execute. The Application records RUNNING to CANCELLED and re-raises the cancellation. The worker then updates the completion and cleans up the child task.

### Q6. Why must `_execute_one` not call `cancel_task` again after running cancellation?

> Application.execute has already recorded RUNNING to CANCELLED before it re-raises CancelledError. Calling cancel_task again would attempt a second cancellation transition and could create an illegal CANCELLED-to-CANCELLED transition.

### Q7. Why must CancelledError be re-raised?

> Re-raising preserves cancellation as cancellation. If the worker swallows CancelledError, the child task may look successful even though cancellation was requested.

### Q8. What is the `get`, `task_done`, and `join` contract?

> Every successful queue.get path must call task_done exactly once. Queue.join returns only after the unfinished-task counter reaches zero.

### Q9. Why does the sentinel call `task_done`?

> Putting the sentinel into the queue increments the unfinished-task counter just like any other put. After the runner gets the sentinel, it must call task_done before exiting.

### Q10. Why await the runner after sending the sentinel?

> Sending the sentinel only requests loop termination. Awaiting the runner confirms that it consumed the sentinel, exited the loop, and did not raise an unexpected exception.

### Q11. What does `await` do?

> Await suspends the current coroutine and gives control back to the event loop. If the awaited object completes normally, the coroutine resumes after the await expression. Await does not permanently terminate the coroutine.

### Q12. Why is software cancellation not a robot emergency stop?

> Python task cancellation only affects the software coroutine chain. It does not prove that a physical actuator has stopped, that braking has completed, or that a certified safety circuit has been activated.

### Q13. What evidence proves that backpressure works?

> With maxsize set to one, the test keeps one item running and one item queued. It proves that the third submission remains pending until queue capacity becomes available.

### Q14. What remains unverified?

> Durable recovery across process restarts, multi-process scheduling, real robot cancellation, and physical emergency-stop behavior remain unverified. The full regression also still has two existing Week 1 failures.

---

## 7. 15 分钟口语练习安排

### 第 1 轮：所有权组（3 分钟）

朗读并脱稿说明：

```text
coroutine -> Task -> task ownership -> completion future -> orphan task
```

回答：**Who owns the runner, the execute child task, and the completion future?**

### 第 2 轮：Queue 与背压组（3 分钟）

```text
bounded queue -> maxsize -> queue full -> await put -> capacity available
```

回答：**What exactly does the backpressure test prove?**

### 第 3 轮：取消边界组（3 分钟）

```text
queued cancellation -> running cancellation -> CancelledError
-> Application.execute -> exactly one terminal transition
```

回答：**Who records cancellation in each phase, and why?**

### 第 4 轮：关闭组（3 分钟）

```text
reject submissions -> queue.join -> sentinel -> await runner -> no orphan task
```

回答：**Why is sending the sentinel not enough?**

### 第 5 轮：证据与限制组（3 分钟）

只看关键词做一次极简五段式口述：

```text
Problem -> Decision -> Evidence -> Limitations -> Next Action
```

---

## 8. 实时口语教练提示词

如果使用语音模式，可直接发送：

```text
Act as my technical English speaking coach. I am a Java engineer learning
Python asyncio engineering for an industrial robot operations agent. Today I
implemented a single-consumer AsyncTaskWorker with a bounded FIFO queue,
explicit task ownership, queued and running cancellation, graceful shutdown,
and orphan-task checks.

Ask me one question at a time about task ownership, bounded queues,
backpressure, completion futures, cancellation propagation, queued versus
running cancellation, queue.join, task_done, sentinels, awaiting the runner,
graceful shutdown, orphan tasks, and evidence boundaries.

After each answer:
1. correct only the most important grammar or technical-accuracy issue;
2. give one natural alternative sentence;
3. ask me to repeat only the corrected sentence;
4. do not ask me to restart the whole explanation after a small correction;
5. do not claim that the full regression passed;
6. do not describe software cancellation as a robot emergency stop.

At the end, ask me for a three-minute explanation in this order:
Problem, Decision, Evidence, Limitations, Next Action.
```

---

## 9. 今日英文开发日志

### 9.1 修订完成版

```text
Goal:
Today, I implemented an AsyncTaskWorker with a bounded FIFO queue, explicit
task ownership, cancellation, and graceful shutdown. The worker exposes four
public operations: start, submit, cancel, and close. Internally, it uses a
runner loop and a child task to execute each item. It delegates business
execution to the Application instead of duplicating its domain logic.

Problem:
The main challenge was controlling asynchronous task lifecycles. An unbounded
queue may consume too much memory and eventually cause an out-of-memory error.

Decision:
I used a bounded queue to limit the number of queued items and apply
backpressure. When the queue is full, a new submission waits until capacity
becomes available. The queue preserves FIFO ordering. A queued cancellation
does not invoke the operation, while a running cancellation is propagated to
Application.execute. During graceful shutdown, the worker rejects new
submissions, drains the queue, sends a sentinel, and awaits the runner.

Evidence:
The Worker test suite ran 16 tests, and all 16 passed. The original 15-test
suite also passed five consecutive runs. The 10 W02-D01 baseline tests passed.
The tests verified FIFO ordering, bounded-queue backpressure, queued and
running cancellation, completion handling, idempotent lifecycle operations,
graceful shutdown, and the absence of orphan tasks. A real Application
integration test confirmed a single RUNNING-to-CANCELLED transition.

Limitation:
The worker currently uses an in-memory queue, so queued items do not survive a
process restart. Software cancellation is not a robot emergency stop and does
not prove that physical equipment has stopped safely. The full regression
still has two existing Week 1 failures.

Next Action:
My next action is to document the Worker lifecycle and cancellation boundaries,
save the test evidence, and record the two remaining regression failures.
```

### 9.2 可替换模板

```text
Goal:
Today, I implemented [component] with [main engineering properties].

Problem:
The main challenge was [technical problem and consequence].

Decision:
I decided to [design decision]. This design ensures that [observable behavior].

Evidence:
I verified [actual test count, command, or artifact]. The tests proved [behavior].

Limitation:
[Current system limitation]. [Safety or evidence boundary].

Next Action:
My next action is to [specific next engineering step].
```

---

## 10. 交付前自检清单

- [ ] 我能解释 Task owner 为什么必须保存、取消并回收子 Task。
- [ ] 我能说清楚有界 Queue 满时 `await put()` 如何形成背压。
- [ ] 我能区分 Task 与 completion Future。
- [ ] 我能区分排队取消和运行中取消的领域状态 owner。
- [ ] 我能解释为什么 `_execute_one` 不能在运行中取消后再调用 `cancel_task()`。
- [ ] 我能说明 `get()` / `task_done()` / `join()` 的计数合同。
- [ ] 我能解释 sentinel 为什么也要 `task_done()`。
- [ ] 我能解释发送 sentinel 后为什么还要 `await runner`。
- [ ] 我能用英语说明 `await` 是暂停并恢复 coroutine，而不是永久结束。
- [ ] 我没有把 16 项 Worker 通过说成全量回归通过。
- [ ] 我没有把软件 cancellation 说成 robot emergency stop。
- [ ] 我完成了一次 `Problem -> Decision -> Evidence -> Limitations -> Next Action` 口述。
- [ ] 我完成了英文开发日志。

---

## 11. 本日一句话总结

> **I can explain who owns each asynchronous task, how backpressure and cancellation work, how the worker shuts down without orphan tasks, and exactly what today’s evidence does and does not prove.**

---

## 12. 本次文字训练复盘记录

> **记录来源**：W02-D02 学习对话、代码审查、实际测试输出与英文开发日志练习  
> **训练方式**：文字补全、技术纠错、短句朗读、五段式口述组织与英文日志修订  
> **证据限制**：对话中已记录“读完”和文本答案，但没有实时语音录音，因此不能客观评分发音、重音或流利度。

### 12.1 已完成的训练内容

学习者已完成并朗读以下五句核心表达：

```text
The worker owns every child task it creates.
A bounded queue applies backpressure when it is full.
A queued cancellation does not invoke the operation.
During graceful shutdown, the worker first rejects new submissions and drains
the queue, then sends a sentinel and awaits the runner.
After close returns, no worker-owned task remains alive.
```

学习者也完成了 Problem、Decision、Evidence、Limitation 和 Next Action 开发日志初稿，并针对以下内容完成纠错：

- 无界 Queue 的内存风险；
- 有界 Queue 的背压证据；
- public operations 与 internal methods 的区分；
- queued cancellation 不调用 operation；
- graceful shutdown 的 drain、sentinel 和 await runner；
- process restart 后内存 Queue 不可恢复；
- software cancellation 不等于 robot emergency stop。

### 12.2 最值得保留的取消边界表达

```text
Queued cancellation is recorded by Worker.cancel through Application.cancel_task.

Running cancellation is recorded by Application.execute when it catches
CancelledError.

Application.execute records RUNNING to CANCELLED exactly once and then
re-raises CancelledError.

The worker must not call cancel_task again after receiving the propagated
CancelledError.
```

这组表达对应实际集成测试事件链：

```text
PENDING -> APPROVED -> RUNNING -> CANCELLED
```

### 12.3 最值得保留的关闭表达

```text
The worker first rejects new submissions and drains the queue.

It then sends a sentinel and awaits the runner.

Sending the sentinel requests shutdown; awaiting the runner confirms shutdown.

After close returns, no worker-owned task remains alive.
```

### 12.4 最值得保留的 `await` 表达

```text
Await suspends the current coroutine; it does not terminate it permanently.

The event loop can run other tasks while the coroutine is suspended.

When the awaited object completes normally, the coroutine resumes after the
await expression.
```

### 12.5 当前语言优先改进项

1. 单数主语使用第三人称单数：`implements`、`exposes`、`applies`、`drains`。
2. `does not` 后使用动词原形：`does not invoke`。
3. 用 `a bounded queue`，不用 `an bounded queue`。
4. 用 `out-of-memory error`，不只说 `out of memory`。
5. 用一般现在时描述系统行为，用过去时描述已完成的验证。
6. 先说可观察行为，再补充内部方法名，避免口述变成源码列表。

### 12.6 本次训练结论

> **The learner can describe the Worker’s ownership, backpressure, cancellation, and shutdown boundaries in technical English, while keeping the verified evidence separate from process-restart recovery and physical robot safety claims.**

