# W02-D03 Technical English Speaking Prompt V2

这是一套“总控制器 + 阶段卡 + 独立评分卡 + 恢复卡”的多阶段技术英语口语 Prompt 包。

它不是教材，也不是一次性长 Prompt。使用时一次只向口语教练粘贴一张卡，避免提前泄露参考答案。

## 当日主题

```text
idempotency key -> canonical payload -> request fingerprint
-> first create / replay / conflict
-> copy-on-write rollback
-> unique constraint and race condition
-> evidence and PostgreSQL limitations
```

## 阶段顺序

```text
READY
  -> VOCABULARY
  -> MAIN_QUESTION_WAITING
  -> MAIN_QUESTION_EVALUATION
  -> IDEMPOTENCY_FLOW
  -> ATOMICITY_AND_CONCURRENCY
  -> EVIDENCE_AND_LIMITATIONS
  -> DEVELOPMENT_LOG
  -> COMPLETE
```

## 当前事实快照

- D03 定向测试：2026-08-15 实跑 `Ran 12 tests / OK`。
- 全量回归：2026-08-15 实跑 `Ran 113 tests / OK`。
- D03 固定行为由 10 个计划场景覆盖，另保留 2 个个人练习测试。
- PostgreSQL、SQLAlchemy 事务、唯一约束竞争和跨进程行为：`UNVERIFIED`。
- D03 HTTP Header/201/200/409/422 端到端接线：不能仅凭 Repository 测试声称已验证。
- `docs/design/idempotency-contract.md`、`docs/design/idempotency-postgres-schema.md`、day03 evidence 和 AI usage 记录：生成本包时未找到。

若后续测试数量或状态变化，应先更新阶段卡中的 evidence snapshot，不得沿用旧数字。

## 使用规则

1. 按 `START-HERE.md` 操作。
2. Main Question 提问前不要粘贴 `02b-main-question-evaluate.md`。
3. `Answer complete` 只允许评分，不自动切换阶段。
4. `go next` 只执行当前阶段卡明确规定的下一动作。
5. 回答达到标准后立即停止重试。
6. 教练偏离协议时使用 `99-protocol-recovery.md`。

