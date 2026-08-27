# W02-D03 技术英语及口语训练手册

> **主题**：API 幂等、canonical payload、请求指纹、重放与冲突、原子提交、回滚和数据库并发边界  
> **适用背景**：Java 工程师向 Python 工程迁移；工业任务服务 Week 2 第三天  
> **今日目标**：能够用英语准确说明幂等创建的请求身份、内容指纹、三分支行为、事务原子性、测试证据以及尚未验证的 PostgreSQL 边界。  
> **训练依据**：`W02_D03_API幂等性与数据库事务.md` 第 10、21 节，以及 W02-D03 当天实际测试结果。

---

## 0. 证据原则：先说明验证范围，再描述系统能力

技术英语不是把实现说得更强，而是把**问题、决策、证据和限制**说得更准确。

### 0.1 今天可以如实描述的事实

- W02-D03 幂等套件实际运行 12 项测试并全部通过；
- 其中 10 个场景来自当天固定验收要求，另有 2 个个人练习回归测试；
- 全量回归实际运行 97 项测试并全部通过；
- canonical JSON 不受字典键插入顺序影响；
- NaN 和非 JSON 对象会在写入前被拒绝；
- fingerprint 必须是 64 位小写十六进制 SHA-256 摘要；
- 同 key、同 fingerprint 会重放原任务，不创建第二个任务；
- 同 key、不同 fingerprint 会产生明确冲突；
- 空 key 和非法 fingerprint 不产生任务或幂等记录；
- 提交前故障后，task count 和 record count 都为 0；
- 新 key 与重复 task ID 的组合不会多写幂等记录；
- response body 每次读取都会得到新对象；
- W01 Repository 的 `create/get/save_transition/list_events` 四个方法仍然可用；
- 创建审计由幂等记录承担，没有伪造 `PENDING -> PENDING` 状态事件。

### 0.2 今天不能宣称已经证明的内容

- PostgreSQL 唯一约束已经实际创建并验证；
- SQLAlchemy `Session.begin()` 已连接真实数据库运行；
- 两个进程或多个服务实例的并发竞争已经测试；
- 数据库隔离级别、锁行为和真实 rollback 已验收；
- 网络消息、外部 API 或机器人动作实现了 exactly-once；
- 应用幂等能够永久去重所有相似请求；
- Copy-on-write 内存测试等价于真实数据库事务测试。

最重要的证据边界句：

```text
The in-memory idempotency contract is verified, but PostgreSQL concurrency
and transaction behavior remain unverified.
```

每说一个工程结论，都问自己：

> **What test, output, or artifact proves this claim?**

---

## 1. 今日训练目标与路线

完成本手册后，你应该能够：

1. 准确使用 10 个今日核心术语；
2. 区分 idempotency key、request fingerprint、task ID 和 correlation ID；
3. 说明首次创建、同请求重放和不同请求冲突三个分支；
4. 说明 canonical payload 为什么不包含服务器生成的 task ID；
5. 解释 partial write、atomic commit 和 rollback；
6. 解释为什么应用层“先查再写”不能关闭数据库 race condition；
7. 回答正式教程第 21 节的四个面试问题；
8. 用 `Problem -> Decision -> Evidence -> Limitations -> Next Action` 完成 2～3 分钟说明；
9. 写一段 120～160 词、证据不越级的英文开发日志。

建议训练顺序：

```text
术语 -> 六句核心表达 -> 三分支行为 -> 原子性与并发
-> 四个面试问题 -> 五段式口述 -> 英文开发日志
```

---

## 2. 今日十个核心技术术语

| 术语 | 中文 | 本日语境中的准确含义 | 可直接使用的句子 |
|---|---|---|---|
| idempotency key | 幂等键 | 客户端为一次业务请求提供并在重试时复用的身份 | `The client reuses the same idempotency key when it retries the request.` |
| canonical payload | 规范化请求载荷 | 按冻结规则得到稳定 JSON 表示的客户端请求内容 | `The server creates a canonical payload before computing the hash.` |
| request fingerprint | 请求指纹 | canonical payload 的 SHA-256 摘要，用于比较请求内容 | `The request fingerprint identifies the content of the original request.` |
| replay | 重放 | 返回第一次已经提交的任务和响应，不重复创建 | `A matching key and fingerprint replay the original result.` |
| unique constraint | 唯一约束 | 数据库用于关闭并发重复插入竞态的最终防线 | `A database unique constraint prevents two transactions from inserting the same scoped key.` |
| atomic commit | 原子提交 | task 和 idempotency record 要么一起提交，要么都不提交 | `The task and record must be committed atomically.` |
| rollback | 回滚 | 事务失败后撤销该事务中的全部写入 | `The transaction rolls back both writes when an error occurs.` |
| partial write | 部分写入 | 只留下 task 或只留下 record 的错误状态 | `The transaction boundary prevents a partial write.` |
| race condition | 竞态条件 | 并发执行顺序影响最终结果，例如两个事务都先读到 key 不存在 | `A select-then-insert sequence has a race condition.` |
| transaction boundary | 事务边界 | 被同一次 commit/rollback 控制的一组数据库操作 | `The task row and idempotency row share one transaction boundary.` |

### 2.1 辅助术语

| 术语 | 准确用法 |
|---|---|
| retry | 客户端再次发送请求 |
| duplicate request | 重复到达的请求；是否为合法重试仍需比较 key 与 fingerprint |
| conflict | 同一 key 被不同 fingerprint 复用 |
| unique violation | 数据库唯一约束冲突 |
| copy-on-write | 先修改副本，在故障点后统一发布状态 |
| failure injection | 人为注入失败以验证错误路径 |
| server-generated field | 由服务端生成、不能进入本次请求指纹的字段 |
| exactly-once | 更强的分布式保证；本日实现不证明它 |

### 2.2 ??????????PASSED?

????????????????????????????????

#### 1. Idempotency key

```text
The client supplies the idempotency key.
The client reuses the original idempotency key when it retries the same request.
```

#### 2. Canonical payload

```text
The server serializes the client payload into a stable canonical JSON
representation with sorted keys.
The canonical payload excludes the server-generated task ID.
```

#### 3. Request fingerprint

```text
The request fingerprint is a 64-character SHA-256 hexadecimal digest.
The server compares fingerprints to determine whether a retry contains the same request content.
If the same idempotency key has a different fingerprint, the server rejects
the request as an idempotency conflict.
```

#### 4. Replay

```text
The client retries the request, but the server replays the original result
instead of repeating the creation operation.
The server replays the original task and response without creating a second task.
```

#### 5. Unique constraint

```text
An application-level check is insufficient because two transactions may check
the key at the same time and both observe that it is absent.
This select-then-insert sequence has a race condition.
A unique constraint prevents two transactions from inserting the same scoped idempotency key.
After a unique-key conflict, the application reloads the committed record and
compares the fingerprints.
```

#### 6. Atomic commit

```text
The task and idempotency record are committed atomically.
The valid count combinations are one task and one record, or zero tasks and zero records.
Today?s test verifies the all-or-nothing behavior of the in-memory repository.
It does not prove PostgreSQL atomic commits.
```

#### 7. Rollback

```text
If the pre-commit hook fails, the repository does not publish the working copy.
Observing an exception alone does not prove rollback. The test must also verify
that no partial state remains.
The test observes the error and verifies that both counts remain zero.
```

#### 8. Partial write

```text
A partial write occurs when only one of the two related records is persisted.
If the task exists without its idempotency record, a retry may create a duplicate task.
If the record exists without its task, the server cannot replay the original result correctly.
The transaction boundary prevents this inconsistent state.
```

#### 9. Race condition

```text
Two concurrent transactions may both observe that the idempotency key is absent
and then attempt to insert a record.
An in-process lock cannot solve this race across multiple service instances
because they do not share the same lock, even though they access the same database.
Cross-process race handling remains unverified without PostgreSQL integration tests.
```

#### 10. Transaction boundary

```text
The task and idempotency record share one transaction boundary.
If either write fails, the transaction rolls back both writes.
The database transaction boundary does not include the external robot action.
The PostgreSQL transaction boundary has not been executed today.
```

### 2.3 ???????

| ???? | ???? | ?? |
|---|---|---|
| `automatic` | `atomically` | ??? vs. ??? |
| `the transaction will fallback` | `the transaction rolls back` | ???? vs. ???? |
| `make a fingerprint` | `compute a request fingerprint` | ????????? |
| `propageted conflict error` | `rejects the request as an idempotency conflict` | ????????? |
| `old result` | `original committed result` | ??????????? |
| `in dictionary key order` | `with sorted keys` | ????? |
| `two transactions will ...` | `two transactions may ...` | ?????????? |
| `because that share` | `because they do not share the same lock` | ????????? |

### 2.4 ????

```text
Training result: PASSED

The learner can accurately describe all ten terms while keeping the in-memory
evidence separate from PostgreSQL behavior and external robot actions.
```

---

## 3. 四种身份不要混淆

### 3.1 Idempotency key

回答：**这是哪一次客户端业务请求？**

```text
The idempotency key is supplied by the client and reused across retries.
```

### 3.2 Request fingerprint

回答：**这次请求携带的业务内容是否与第一次相同？**

```text
The fingerprint is computed from the validated canonical client payload.
```

### 3.3 Task ID

回答：**服务端创建的是哪一个任务？**

```text
The task ID is generated by the server after the request fingerprint is computed.
```

服务器生成的 task ID 不能进入 request fingerprint：每次重试都可能生成不同 ID，从而把合法重试误判成冲突。

### 3.4 Correlation ID

回答：**哪些日志属于同一条调用或处理链路？**

```text
A correlation ID links related log entries, but it does not replace the idempotency key.
```

### 3.5 一句话区分

```text
The idempotency key identifies the client request, the fingerprint identifies
its content, the task ID identifies the created resource, and the correlation
ID links related logs.
```

---

## 4. 六句核心表达

先逐句朗读，再脱稿复述：

```text
The client supplies an idempotency key.

The server hashes a canonical request body.

The same key and fingerprint replay the original result.

The same key with a different fingerprint is a conflict.

The task and idempotency record share one transaction boundary.

The in-memory contract is verified; PostgreSQL concurrency is pending.
```

扩展边界句：

```text
Application-level idempotency does not guarantee exactly-once delivery or
exactly-once robot execution.
```

---

## 5. 三分支行为的英语表达

### 5.1 首次请求

```text
On the first request, no record exists for the normalized key.

The repository creates the task and the idempotency record in one atomic operation.

The result has created set to true, and the HTTP adapter can return status 201.
```

### 5.2 同 key、同 fingerprint

```text
If the client retries with the same key and the same fingerprint, the server
replays the original task and response.

The result has created set to false, and no second task or record is created.

The stored record preserves the original creation status, while the current
HTTP response can be mapped to status 200.
```

### 5.3 同 key、不同 fingerprint

```text
If the same key is reused with a different fingerprint, the server rejects the
request as an idempotency conflict.

The adapter maps this conflict to HTTP status 409.

The existing task and record remain unchanged.
```

### 5.4 决策表

| 场景 | 英语表达 | 当前请求结果 | 写入结果 |
|---|---|---|---|
| 新 key | `first request` | `201 / created=true` | 一个 task + 一个 record |
| 同 key、同 fingerprint | `replay` | `200 / created=false` | 无新增 |
| 同 key、不同 fingerprint | `conflict` | `409` | 无新增 |
| 空 key | `invalid request` | `422` | 无写入 |
| 提交前故障 | `injected failure` | 异常传播 | task/record 都为 0 |

---

## 6. Canonical payload 与 fingerprint

### 6.1 为什么需要 canonical payload

```text
Dictionary insertion order must not change the request identity.

The implementation sorts object keys, removes unnecessary separators, uses
UTF-8, and rejects non-finite JSON values.

The server then computes a SHA-256 digest from the canonical bytes.
```

### 6.2 指纹包含什么

```text
The request fingerprint includes validated client-controlled fields that affect
task creation, such as workstation ID, deadline, priority, and retry limit.
```

### 6.3 指纹不包含什么

```text
It does not include the server-generated task ID, creation timestamp, or
correlation ID, because those values may change between retries.
```

### 6.4 证据边界

本日实现冻结的是教材内 Python JSON 序列化轮廓，不应夸大为任意语言通用的 canonical JSON 标准。

```text
The current canonicalization rule is stable within the frozen Python contract.
It does not prove byte-for-byte compatibility with every JSON implementation.
```

---

## 7. Atomic commit、rollback 与 partial write

### 7.1 Atomic commit

```text
An atomic commit makes the task and the idempotency record visible together.
The system must never expose only one of them as a committed result.
```

### 7.2 Partial write

```text
A partial write occurs when the task is stored but the idempotency record is
missing, or when the record exists without its task.
```

如果 task 已写入但 record 丢失，客户端重试可能创建第二个 task；如果 record 存在但 task 不存在，重放无法返回原结果。

### 7.3 Rollback

```text
If a failure occurs before commit, the operation must roll back both writes.
The observed task count and record count must remain zero.
```

### 7.4 Copy-on-write 的准确描述

```text
The in-memory repository copies its state, modifies only the working copy,
invokes the failure hook, and publishes the new state only after that hook succeeds.
```

不要说：

```text
The copy-on-write test proves PostgreSQL transactions.
```

应说：

```text
The copy-on-write test verifies the all-or-nothing behavior of the in-memory
repository contract. It does not verify database isolation or locking.
```

---

## 8. Unique constraint 与 race condition

### 8.1 为什么先查再写不够

```text
Two concurrent transactions may both check the key before either transaction
inserts its record. Both transactions can therefore observe that the key is absent.
```

并发时间线：

```text
Transaction A: SELECT -> no record
Transaction B: SELECT -> no record
Transaction A: INSERT
Transaction B: INSERT
```

### 8.2 唯一约束的作用

```text
A unique constraint is the database-level correctness boundary. It allows one
insert to succeed and rejects the competing insert.
```

生产设计通常使用带作用域的复合唯一约束：

```text
UNIQUE (tenant_id, endpoint, idempotency_key)
```

### 8.3 冲突后为什么重查

```text
After a unique-key conflict, the application must reload the committed record
and compare its fingerprint with the attempted fingerprint.

A matching fingerprint means replay. A different fingerprint means conflict.
```

不能把所有 `IntegrityError` 都当成 replay，因为它也可能来自重复 task ID、外键或 CHECK 约束。

### 8.4 当前证据边界

```text
The unique-constraint design has been reviewed, but it has not been executed
against PostgreSQL. Cross-process race handling remains pending.
```

---

## 9. 容易混淆的英语点

### 9.1 `retry`、`replay` 与 `repeat`

- `retry a request`：客户端再次发送请求；
- `replay the original result`：服务端返回第一次保存的结果；
- `repeat an operation`：再次执行操作，可能产生第二次副作用。

```text
The client retries the request, but the server replays the result instead of
repeating the creation operation.
```

### 9.2 `atomic` 与 `automatic`

错误：

```text
The task and record are committed automatic.
```

正确：

```text
The task and record are committed atomically.
```

- `atomic`：原子的、不可分割的；
- `automatically`：自动地。

### 9.3 `constraint` 与 `restriction`

数据库正式术语使用 `unique constraint`，不用泛化的 `unique restriction`。

### 9.4 `fingerprint of` 与 `fingerprint for`

推荐：

```text
The server computes a fingerprint of the canonical payload.

The fingerprint for this request is a 64-character SHA-256 digest.
```

### 9.5 一般现在时与过去时

描述系统行为用一般现在时：

```text
The server compares the fingerprints.
The repository rejects a conflicting request.
The transaction boundary prevents partial writes.
```

描述已完成验证用过去时：

```text
All 12 idempotency tests passed.
The full regression ran 97 tests and passed.
```

描述尚未验证用现在完成时否定或 `remain pending`：

```text
PostgreSQL concurrency has not been verified.
The database integration tests remain pending.
```

### 9.6 常见中式表达修正

| 不推荐 | 推荐 | 原因 |
|---|---|---|
| `same key same request` | `the same key with the same fingerprint` | 补全介词和冠词 |
| `return old result` | `replay the original result` | 技术语义更准确 |
| `make a fingerprint` | `compute a request fingerprint` | `compute` 更自然 |
| `the data rollback` | `the transaction rolls back` | rollback 在这里作动词 |
| `avoid data half written` | `prevent a partial write` | 标准工程表达 |
| `database unique index can solve concurrency` | `a unique constraint closes the duplicate-insert race` | 不夸大为解决全部并发问题 |
| `the test proves atomicity` | `the test verifies in-memory all-or-nothing behavior` | 限定证据范围 |
| `exactly once request` | `application-level idempotency` | 两个概念不同 |

---

## 10. Problem -> Decision -> Evidence -> Limitations -> Next Action

### 10.1 口述提纲

| 段落 | 要回答的问题 | 关键词 |
|---|---|---|
| Problem | 网络重试为什么可能产生重复任务？ | lost response, retry, duplicate side effect |
| Decision | 如何识别相同请求并保证全有或全无？ | key, canonical payload, fingerprint, create_once, transaction boundary |
| Evidence | 实际运行证明了哪些行为？ | 12 idempotency tests, 97 regression tests, zero-zero rollback |
| Limitations | 哪些数据库和外部边界仍未证明？ | PostgreSQL, unique constraint, cross-process race, exactly-once |
| Next Action | 下一阶段做什么？ | schema draft, database integration, concurrency test |

### 10.2 2～3 分钟参考说明

#### Problem

> In W02-D03, I needed to prevent duplicate task creation when a client retries
> a request after a timeout or a lost response. A retry may represent the same
> business request, but blindly executing it again could create a second task.
> Checking only the idempotency key would also be unsafe because a client might
> reuse the same key with different request content.

#### Decision

> I separated request identity from request content. The client supplies an
> idempotency key, and the server computes a SHA-256 fingerprint from a canonical
> client payload. The fingerprint excludes server-generated fields such as the
> task ID. On the first request, the repository creates the task and the
> idempotency record together. The same key and fingerprint replay the original
> task and response without creating another task. The same key with a different
> fingerprint raises an idempotency conflict.

> I used a copy-on-write repository as the standard-library fallback. It modifies
> working copies of the task, event, and idempotency tables and publishes them
> only after the injected pre-commit hook succeeds. This prevents an observable
> partial write in the in-memory contract.

#### Evidence

> I ran 12 idempotency tests successfully. Ten scenarios came from the fixed
> W02-D03 contract, and two additional tests were retained as coding practice.
> The tests covered stable canonical JSON, invalid JSON values, SHA-256 format,
> first creation, replay, conflict, invalid keys, rollback, duplicate task IDs,
> fresh response objects, and the inherited Repository methods. I also ran the
> full regression suite, and all 97 tests passed. The failure-injection test
> confirmed that both the task count and record count remained zero.

#### Limitations

> These results verify the in-memory contract only. PostgreSQL, SQLAlchemy
> transactions, database isolation, unique-constraint races, and cross-process
> behavior have not been executed. The implementation also does not guarantee
> exactly-once message delivery or exactly-once robot execution.

#### Next Action

> My next action is to document the PostgreSQL schema and transaction boundary.
> In a later integration step, I need to create the unique constraint, implement
> the database Repository, inject transaction failures, and run concurrent
> integration tests against a real PostgreSQL instance.

### 10.3 30 秒极简版

> I implemented idempotent task creation with a client-supplied key and a
> SHA-256 fingerprint of the canonical request payload. The first request creates
> the task and record, the same request replays the original result, and different
> content with the same key is rejected. A copy-on-write boundary prevents partial
> in-memory writes. All 12 idempotency tests and all 97 regression tests passed,
> but PostgreSQL concurrency and exactly-once external effects remain unverified.

---

## 11. 正式技术英语实练：四个面试问题

这四题来自 W02-D03 正式教程第 21 节，是今日口语核心 Gate。

### Q1. What is included in the request fingerprint?

回答必须包含：

- 经过验证、会影响创建结果的客户端字段；
- canonical payload；
- 不包含 task ID、created-at 或 correlation ID；
- 服务器生成字段可能在重试间变化。

参考回答：

> The request fingerprint includes the validated client-controlled fields that
> affect task creation. In this contract, those fields include the workstation
> ID, deadline, priority, and retry limit. The server serializes them as a
> canonical payload and computes a SHA-256 digest. It excludes the server-generated
> task ID, creation timestamp, and correlation ID because those values may change
> between retries and would incorrectly turn a valid retry into a conflict.

### Q2. Why does a unique constraint matter under concurrency?

回答必须包含：

- 两个事务可能同时查到 key 不存在；
- 应用层 select-then-insert 有 TOCTOU 竞态；
- 唯一约束是数据库最终防线；
- 冲突后仍需重查 fingerprint。

参考回答：

> A unique constraint matters because two concurrent transactions may both
> check the idempotency key before either transaction inserts its record. An
> application-level select-then-insert check therefore has a race condition.
> The database unique constraint allows only one insert to succeed. After the
> competing insert is rejected, the application must reload the committed record
> and compare fingerprints to distinguish a replay from an idempotency conflict.

### Q3. What does the in-memory copy-on-write test prove?

回答必须包含：

- 只证明进程内 Repository 合同；
- task 与 record 全有或全无；
- 故障点在状态发布前；
- 不证明数据库隔离、锁或跨进程并发。

参考回答：

> The in-memory copy-on-write test proves the all-or-nothing behavior of the
> Repository contract within one process. The repository modifies working copies
> and publishes them only after the pre-commit hook succeeds. When the hook fails,
> both the task count and record count remain zero. The test does not prove
> PostgreSQL isolation, database locking, or cross-process concurrency behavior.

### Q4. What remains unverified without PostgreSQL?

回答至少包含：

- 真实唯一约束；
- 并发冲突处理；
- 事务隔离；
- 数据库 rollback；
- SQLAlchemy Session 行为。

参考回答：

> Without PostgreSQL, the real unique constraint, concurrent insert handling,
> transaction isolation, locking, and database rollback behavior remain
> unverified. The SQLAlchemy Session boundary has also not been executed against
> a real database. The current standard-library tests verify the in-memory
> contract, not the production database implementation.

---

## 12. 追加追问题库

### Q5. Why is the task ID excluded from the fingerprint?

> The task ID is generated by the server and may be different on every retry.
> Including it would make the same client request produce a different fingerprint.

### Q6. Why is storing only the idempotency key insufficient?

> The key identifies the request attempt, but it does not prove that the request
> content is unchanged. The stored fingerprint is required to detect key reuse
> with different content.

### Q7. Why should the record store the original response?

> The original response is a snapshot of the first committed creation result.
> Rebuilding the response from the current task state could return a different
> result after the task has transitioned.

### Q8. What is a partial write in this design?

> A partial write means that only the task or only the idempotency record becomes
> visible. Either case breaks safe retry behavior.

### Q9. Why is returning HTTP 409 not enough to prove correctness?

> A correct status code does not prove that no state was modified. The test must
> also verify that the existing task and record counts remain unchanged.

### Q10. Why can’t an in-process lock replace a database unique constraint?

> An in-process lock protects only one process. It cannot coordinate multiple API
> processes, containers, or service instances that share the same database.

### Q11. What is the difference between flush and commit?

> Flush sends pending SQL statements to the database within the current
> transaction. Commit ends and persists the transaction. A successful flush can
> still be followed by a rollback.

### Q12. Does idempotency guarantee exactly-once robot execution?

> No. The database transaction does not atomically include network delivery or a
> physical robot action. Application-level idempotency prevents duplicate task
> creation within its contract, but external effects require separate controls.

---

## 13. 15 分钟口语训练安排

### 第 1 轮：身份与内容（3 分钟）

只看关键词复述：

```text
idempotency key -> canonical payload -> request fingerprint
-> task ID -> correlation ID
```

回答：**How are the key, fingerprint, task ID, and correlation ID different?**

### 第 2 轮：三分支行为（3 分钟）

```text
first request -> replay -> conflict -> no second task
```

回答：**What happens in each idempotency branch?**

### 第 3 轮：原子性（3 分钟）

```text
working copy -> before-commit failure -> publish -> rollback -> zero-zero
```

回答：**How does the in-memory implementation prevent a partial write?**

### 第 4 轮：并发与数据库（3 分钟）

```text
select-then-insert -> race condition -> unique constraint
-> reload record -> compare fingerprint
```

回答：**Why is application-level checking insufficient under concurrency?**

### 第 5 轮：证据与限制（3 分钟）

```text
12 idempotency tests -> 97 regression tests -> memory verified
-> PostgreSQL pending -> not exactly-once
```

回答：**What did you verify, and what remains pending?**

---

## 14. 实时口语教练协议

训练时遵守以下规则：

1. 每次只问一个问题；
2. 学员说完 `Answer complete.` 后才反馈；
3. 反馈先检查技术事实，再检查英语；
4. 每轮只优先修正一个最重要的问题；
5. 不因口音或停顿打断回答；
6. 学员重答通过后才进入下一题；
7. 所有证据必须使用当天真实结果；
8. 不允许把 PostgreSQL 或 exactly-once 写成已验证。

反馈卡格式：

```text
Technical accuracy:
Evidence boundary:
English clarity:
Best sentence:
One priority correction:
Improved version:
Retry required: yes/no
```

---

## 15. 英文开发日志写作

### 15.1 写作要求

- 120～160 词；
- 使用过去时描述已完成测试；
- 使用一般现在时描述系统行为；
- 必须包含 Decision、Fingerprint、Replay and conflict、Transaction boundary、Evidence、Unverified boundary；
- 必须写明 `12 idempotency tests` 和 `97 regression tests`；
- 必须写明 PostgreSQL 未验收；
- 不得声称 exactly-once。

### 15.2 填空骨架

```text
W02-D03 Technical English Log

Decision:
I added ...

Fingerprint:
The server computes ... from ...
It excludes ... because ...

Replay and conflict:
The same key and fingerprint ...
A different fingerprint ...

Transaction boundary:
The task and idempotency record ...
An injected failure ...

Evidence:
I ran ...
The tests verified ...

Unverified boundary:
PostgreSQL ...
This implementation does not guarantee ...
```

### 15.3 参考日志

> I added an idempotent task-creation contract based on a client-supplied key and
> a SHA-256 request fingerprint. The server computes the fingerprint from a
> canonical client payload and excludes server-generated fields such as the task
> ID. The same key and fingerprint replay the original result without creating a
> second task, while different content with the same key raises an idempotency
> conflict. The task and idempotency record share one in-memory copy-on-write
> boundary. An injected pre-commit failure left both counts at zero, preventing a
> partial write. I ran 12 idempotency tests and the full 97-test regression suite;
> all tests passed. These results verify the in-memory contract only. PostgreSQL
> uniqueness, concurrent insert handling, isolation, and transaction rollback
> remain unverified. This implementation does not guarantee exactly-once message
> delivery or exactly-once robot execution.

参考日志用于完成独立写作后的对照，不建议第一遍直接抄写。

---

## 16. 写作自检清单

- [ ] 我是否说明 key 由客户端提供？
- [ ] 我是否说明 fingerprint 来自 canonical client payload？
- [ ] 我是否排除了服务器生成的 task ID？
- [ ] 我是否区分了 replay 和 conflict？
- [ ] 我是否说明 task 与 record 全有或全无？
- [ ] 我是否用 `partial write` 和 `rollback`？
- [ ] 我是否写了真实测试数量 `12` 和 `97`？
- [ ] 我是否明确 PostgreSQL 仍未验证？
- [ ] 我是否避免声称 exactly-once？
- [ ] 我的全文是否在 120～160 词？

---

## 17. 今日口语验收标准

### 17.1 必须通过

- [ ] 能准确解释十个核心术语；
- [ ] 能区分 key、fingerprint、task ID 和 correlation ID；
- [ ] 能说清首次、重放、冲突三分支；
- [ ] 能解释为什么 fingerprint 不包含 task ID；
- [ ] 能解释 atomic commit、rollback 和 partial write；
- [ ] 能解释唯一约束为什么对并发重要；
- [ ] 能准确回答正式教程第 21 节四题；
- [ ] 能说出实际证据：`12 idempotency tests / 97 regression tests / OK`；
- [ ] 能明确说出 PostgreSQL concurrency remains pending；
- [ ] 不把应用幂等描述成 exactly-once 或机器人安全保证。

### 17.2 建议达到

- [ ] 完成 30 秒极简版；
- [ ] 完成 2～3 分钟五段式说明；
- [ ] 每个正式面试题能连续回答 30～60 秒；
- [ ] 完成 120～160 词英文开发日志；
- [ ] 记录至少三处自己的语言修正。

---

## 18. 训练记录模板

```text
W02-D03 Technical English Training Record

Core terms completed:
Six core sentences completed:
30-second explanation completed:
2-to-3-minute explanation completed:
Q1 fingerprint:
Q2 unique constraint:
Q3 copy-on-write evidence:
Q4 PostgreSQL boundary:
Development log word count:
Best sentence:
Three self-corrections:
Unverified items:
Final speaking result: PASSED / RETRY / NOT ASSESSED
```

---

## 19. 一页速查卡

### 核心模型

```text
key = request identity
fingerprint = request content
task ID = created resource identity
correlation ID = log-chain identity
```

### 三分支

```text
new key -> create task + record -> 201
same key + same fingerprint -> replay -> 200
same key + different fingerprint -> conflict -> 409
```

### 原子性

```text
task + record -> one transaction boundary
failure before commit -> rollback -> zero task / zero record
```

### 并发

```text
select-then-insert -> race condition
unique constraint -> one winner
reload + compare fingerprint -> replay or conflict
```

### 真实证据

```text
12 idempotency tests: OK
97 full regression tests: OK
in-memory contract: verified
PostgreSQL concurrency: pending
exactly-once robot execution: not claimed
```

### 最重要的六句

```text
The client supplies an idempotency key.
The server hashes a canonical request body.
The same key and fingerprint replay the original result.
The same key with a different fingerprint is a conflict.
The task and idempotency record share one transaction boundary.
The in-memory contract is verified; PostgreSQL concurrency is pending.
```
