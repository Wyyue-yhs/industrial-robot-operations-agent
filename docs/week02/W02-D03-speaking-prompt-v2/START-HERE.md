# Start Here

## 初始化

在新的语音练习会话中，将下面两张卡合并在同一条初始化消息中粘贴：

1. `00-session-controller.md`
2. `00a-transition-override.md`

教练只能回复：

```text
Coach ready.
```

## 阶段卡顺序

1. `01-vocabulary.md`
2. `02a-main-question-ask.md`
3. 你独立回答，以 `Answer complete` 结束
4. `02b-main-question-evaluate.md`
5. `03-idempotency-flow.md`
6. `04-atomicity-and-concurrency.md`
7. `05-evidence-and-limitations.md`
8. `06-development-log.md`

## Main Question 硬隔离

完成 Main Question 前，绝对不要粘贴 `02b-main-question-evaluate.md`。提问卡不含答案，评分卡才包含私有 rubric。

## 阶段内切换

- 回答后说 `Answer complete`：只触发当前题评分。
- 评分为 PASS 后说 `go next`：提出当前卡的下一道编号题。
- 最后一题通过后说 `go next`：教练宣布本阶段结束并等待下一张卡。
- 不允许教练自行发明活动或提前进入开发日志。

