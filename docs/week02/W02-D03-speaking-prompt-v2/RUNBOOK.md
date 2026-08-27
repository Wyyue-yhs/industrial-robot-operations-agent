# W02-D03 多阶段口语训练完整运行手册

本 Runbook 说明从创建教练会话到最终结束，每一步发送什么、等待什么，以及何时进入下一步。

## 0. 两个控制口令

```text
Answer complete.
go next
```

- `Answer complete.`：当前回答结束，只允许评分。
- `go next`：当前答案已 PASS，执行当前阶段卡规定的下一动作。

不要一次发送整个 Prompt 目录；Main Question 完成前不要发送评分卡。

## 第一步：初始化教练

将 `00-session-controller.md` 和 `00a-transition-override.md` 合并在同一条消息中发送。教练只能回复：

```text
Coach ready.
```

## 第二步：十个核心术语

发送 `01-vocabulary.md`。教练逐个训练十个术语。每个术语按“教练读词 → 你重复 → 你用一句话解释 → 教练纠正”进行。最后回答哪个术语最不清楚，处理完成后说 `go next`。

## 第三步：Main Question 提问

发送 `02a-main-question-ask.md`。教练只问：

```text
How does idempotent task creation handle retries, conflicts, and failures?
```

你独立回答 90～120 秒，最后说 `Answer complete.`。教练应回复 `Please provide the evaluation card.`。

## 第四步：Main Question 评分

发送 `02b-main-question-evaluate.md`。教练输出 Feedback Card。

- RETRY：只修正一个优先问题，重答后说 `Answer complete.`。
- PASS：说 `go next`，教练宣布本阶段结束并等待下一张卡。

## 第五步：幂等执行流

发送 `03-idempotency-flow.md`。本阶段六题，覆盖四种身份、fingerprint 字段、首次请求、重放、冲突和响应快照。

每题循环：

```text
回答 → Answer complete. → Feedback Card → PASS 后 go next
```

第1～5题的 `go next` 提出下一题；第6题的 `go next` 结束阶段。

## 第六步：原子性与并发

发送 `04-atomicity-and-concurrency.md`。本阶段八题，覆盖 partial write、Copy-on-write、rollback、select-then-insert、unique constraint、冲突后重查、进程锁和 transaction boundary。

继续使用同一循环；第8题 PASS 后说 `go next` 结束阶段。

## 第七步：证据与限制

发送 `05-evidence-and-limitations.md`。本阶段六题。只允许使用当前证据：

```text
D03: Ran 12 tests / OK
Full regression: Ran 113 tests / OK
```

旧的 `97` 不是当前数字。PostgreSQL、SQLAlchemy 事务执行、D03 HTTP 端到端接线和缺失交付物必须保留为 `UNVERIFIED/MISSING`。英语流利但夸大证据仍必须 RETRY。

第6题 PASS 后说 `go next` 结束阶段。

## 第八步：分段开发日志

发送 `06-development-log.md`。教练依次请求：Goal、Problem、Decision、Replay and Conflict、Atomicity Evidence、Limitations、Next Action。

每段用一到三句回答，以 `Answer complete.` 结束；PASS 后说 `go next` 请求下一段。

## 第九步：完整口述与最终评分

七段全部通过后，教练询问是否进行 2～3 分钟连续口述。

- 选择 `Yes.`：连续完成，最后说 `Answer complete.`；教练输出最终 Feedback Card 和 Session Result。
- 选择不做：回答 `No. Mark the uninterrupted final delivery as NOT ASSESSED.`；整体最多为 PARTIAL。

## 第十步：保存结果

保存最终结果：

```text
W02-D03 Speaking Session Record

Date:
Vocabulary:
Main Question:
Idempotency Flow:
Atomicity and Concurrency:
Evidence and Limitations:
Development Log:
Final uninterrupted delivery:
Overall:
Best sentence:
Three corrections:
Unverified boundaries:
```

只有实际评分的阶段才能标 PASS。

## 教练跑偏时

发送填写后的 `99-protocol-recovery.md`。常见情况：提前回答、一次问多题、跳过 Feedback Card、擅自切换题目、引用旧证据或夸大 PostgreSQL/HTTP/机器人能力。

恢复后从当前题继续，不需要重启会话。
