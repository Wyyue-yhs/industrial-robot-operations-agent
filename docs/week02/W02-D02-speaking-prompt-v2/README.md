# W02-D02 Technical English Speaking Prompt V2

这套 Prompt 将原来的一份长 Prompt 拆成“总控制器 + 阶段卡 + 评分卡 + 恢复卡”。

## 为什么要拆分

- 当前阶段只向教练暴露当前需要的信息。
- 提问卡不包含参考答案，防止教练抢答。
- 评分标准只在学习者说出 `Answer complete` 后加入会话。
- `go next` 不再同时承担“切换状态”和“开始讲解”两种含义。

## 推荐使用顺序

1. 新建一个语音练习会话。
2. 粘贴 `00-session-controller.md`，等待教练只回复 `Coach ready.`。
3. 粘贴 `01-vocabulary.md`，完成术语热身。
4. 粘贴 `02a-main-question-ask.md`，让教练只提出 Main Question。
5. 自己回答，并以 `Answer complete` 结束。
6. 粘贴 `02b-main-question-evaluate.md`，让教练输出 Feedback Card。
7. 依次使用 `03-design-walkthrough.md`、`04-evidence-and-limitations.md` 和 `05-development-log.md`。
8. 教练偏离流程时，立即粘贴 `99-protocol-recovery.md`，并填写当前状态。

## 重要操作规则

- 一次只粘贴一张阶段卡。
- 不要在提出 Main Question 前粘贴评分卡。
- `Answer complete` 表示“可以评分”，不表示“自动进入下一阶段”。
- 只有你说 `go next`，教练才能结束当前阶段。
- 如果回答正确，不为了凑次数强制重复。

## 状态顺序

```text
READY
  -> VOCABULARY
  -> MAIN_QUESTION_WAITING
  -> MAIN_QUESTION_EVALUATION
  -> DESIGN_WALKTHROUGH
  -> EVIDENCE_AND_LIMITATIONS
  -> DEVELOPMENT_LOG
  -> COMPLETE
```

