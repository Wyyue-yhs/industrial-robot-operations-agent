# 技术英语渐进式掌握与口语训练规范

## 1. 文档目的

本文档定义技术英语口语学习中的三个训练模式、四个掌握状态、升级与降级规则、时间限制和训练记录格式。

它用于解决两个问题：

1. 初学阶段需要看参考答案，不能一开始就强制完全独立回答；
2. 跟读或背诵成功不等于已经能够独立解释技术问题。

本文档只规定训练方法，不包含当天技术问题的标准答案。具体术语、句型和技术事实仍以当天学习计划、技术英语手册和已验证证据为准。

W02-D03 的具体训练材料见：[W02-D03 技术英语及口语训练手册](W02-D03-technical-English-speaking-guide.md)。

## 2. 核心原则

### 2.1 模式与掌握状态必须分开

训练模式表示“本次回答获得了多少帮助”；掌握状态表示“当前已经能够做到什么”。

完整路径为：

```text
GUIDED
  -> GUIDED COMPLETE
  -> SUPPORTED RECALL
  -> SUPPORTED PASS
  -> INDEPENDENT
  -> INDEPENDENT PASS
  -> 跨时间独立复习
  -> STABLE MASTERY
```

### 2.2 看答案不是失败

在 GUIDED 模式中查看参考答案属于正常学习行为。它的目标是理解和建立表达模板，不是证明独立掌握。

### 2.3 跟读不能判定为独立通过

如果完整答案、示例句、句子骨架或关键结论已经在本次回答前显示，则本次回答不能记录为 `INDEPENDENT PASS`。

### 2.4 技术准确性优先于英语自然度

允许停顿、口音和非母语表达，但不允许：

- 改变技术结论；
- 混淆责任边界；
- 夸大测试、数据库、HTTP、并发或安全证据；
- 把未验证内容说成已经执行或证明。

### 2.5 禁止无限重试

每个知识点必须有重试上限和时间上限。达到上限后应降级训练或记录为 `REVIEW_NEEDED`，不能形成死循环。

## 3. 三个训练模式

### 3.1 GUIDED 模式

### 目标

理解技术问题、熟悉标准技术表达、建立发音和句型模板。

### 允许使用的支持

- 打开当天技术英语手册；
- 查看完整参考答案；
- 查看中文解释；
- 由教练分解意群；
- 跟读完整句子；
- 单独练习发音困难的术语或短语；
- 使用教练提供的完整示例句。

### 标准训练流程

1. 教练提出一个问题。
2. 学习者确认问题的中文含义。
3. 学习者查看对应参考答案。
4. 教练将答案拆成两到三个意群。
5. 学习者逐段跟读。
6. 教练一次只纠正一个最重要的问题。
7. 学习者重新说一次完整句子。
8. 学习者用中文说明句子的技术含义和证据边界。

### 完成标准

- 能读出完整句子；
- 能用中文解释句子的技术含义；
- 能指出至少一个关键术语或句型；
- 没有把核心术语混成另一个概念；
- 不要求脱离资料独立重建答案。

### 结果记录

```text
Mode: GUIDED
Result: COMPLETE | REVIEW_NEEDED
Independent mastery: NOT_YET
```

`GUIDED COMPLETE` 只表示完成了理解和模仿，不能写成 PASS 或独立掌握。

### 3.2 SUPPORTED RECALL 模式

### 目标

在不查看完整答案的情况下，依靠有限提示重新组织技术表达。

### 允许使用的支持

- 三到五个关键词；
- 问题的中文大意；
- 句子开头；
- 带空格的句子骨架；
- 技术流程名称或场景名称；
- 一次简短的题意重述。

### 禁止使用的支持

- 完整参考答案；
- 可以直接照读的完整示例句；
- 已经包含全部技术结论的提示；
- 教练在学习者回答前代答。

### 帮助层级

学习者卡住时，按以下顺序增加支持：

1. 重新解释题目；
2. 提供关键词；
3. 提供句子开头；
4. 提供句子骨架；
5. 仍无法回答时，明确降级到 GUIDED。

### 通过标准

- 没有查看完整答案；
- 能根据有限提示表达主要技术含义；
- 技术结论和证据边界正确；
- 允许语法不够自然，但意思必须清楚；
- 最多两次尝试；
- 教练没有在回答前泄露完整结论。

### 结果记录

```text
Mode: SUPPORTED_RECALL
Result: PASS | RETRY | REVIEW_NEEDED
Support used: QUESTION_REPHRASE | KEYWORDS | SENTENCE_STARTER | SENTENCE_FRAME
```

### 3.3 INDEPENDENT 模式

### 目标

在没有资料和提示的情况下，用自己的英语解释技术行为、执行流程、责任边界、证据和限制。

### 训练条件

- 关闭技术英语手册；
- 不显示关键词；
- 不显示句子骨架；
- 不显示之前的标准答案；
- 教练使用不同问法或新场景，避免只测试机械背诵。

### 允许的行为

- 停顿；
- 自我纠正；
- 使用不同但技术等价的表达；
- 请求重复问题，但不能请求关键词后仍算独立回答。

### 独立通过标准

- 不看资料和提示；
- 在约 30 到 90 秒内完成回答；
- 核心技术结论正确；
- 责任边界和证据边界正确；
- 能说明原因，而不是只背一个术语；
- 最多一次 focused retry；
- 教练没有在回答前提供答案内容。

### 结果记录

```text
Mode: INDEPENDENT
Result: PASS | RETRY | REVIEW_NEEDED
Hints used: NONE
```

如果学习者在独立回答前查看了答案或获得关键词，本次模式必须降为 `SUPPORTED_RECALL` 或 `GUIDED`，不能继续记录为 INDEPENDENT。

## 4. 四个掌握状态

### 4.1 GUIDED COMPLETE

表示学习者已经完成理解、跟读和技术含义确认。

不代表：

- 能脱离资料回答；
- 能处理不同问法；
- 能在面试中独立表达。

下一步：进入 SUPPORTED RECALL。

### 4.2 SUPPORTED PASS

表示学习者能够根据有限关键词或句子骨架重建主要表达。

不代表：

- 已经完全脱离提示；
- 已经形成稳定的长期记忆。

下一步：关闭所有资料，进入 INDEPENDENT。

### 4.3 INDEPENDENT PASS

表示学习者在本次训练中，不看资料完成了技术正确、边界准确且可理解的回答。

一次 `INDEPENDENT PASS` 只说明“本次能够独立回答”，还不能证明长期稳定掌握。

下一步：在不同时间使用不同问法再次验证。

### 4.4 STABLE MASTERY

表示知识已经能够跨时间、跨问法稳定提取。

必须同时满足：

- 至少两次独立回答通过；
- 两次发生在不同时间；
- 至少一次使用不同问法或新场景；
- 能回答一个追问；
- 技术结论和证据边界持续正确；
- 没有依赖完整答案、关键词或句子骨架。

推荐复习时间：

```text
当天：完成 GUIDED -> SUPPORTED -> INDEPENDENT
次日：使用新问法完成一次 INDEPENDENT 回忆
本周结束：完成一次场景迁移或面试式追问
```

结果记录：

```text
Mode: INDEPENDENT
Result: STABLE_MASTERY
Independent passes: 2+
Transfer question: PASS
```

## 5. 升级、降级与退出规则

### 5.1 正常升级

```text
GUIDED COMPLETE
  -> 关闭完整答案
SUPPORTED PASS
  -> 移除关键词和句子骨架
INDEPENDENT PASS
  -> 安排跨时间复习
STABLE MASTERY
```

### 5.2 降级规则

```text
INDEPENDENT 失败
  -> 降到 SUPPORTED RECALL，只给有限提示

SUPPORTED RECALL 两次失败
  -> 降到 GUIDED，重新理解和跟读

GUIDED 仍然困难或超过时间
  -> 标记 REVIEW_NEEDED，结束当前知识点
```

降级不是失败，而是对支持强度的调整。

### 5.3 答案泄露规则

如果教练在独立尝试前给出了实质答案：

- 当前独立题视为被污染；
- 不能自动判定 `INDEPENDENT PASS`；
- 可以转为 GUIDED 练习；
- 后续必须换一个不同问法或场景重新进行独立验证。

重新打开一个聊天不能让已经看过的答案消失。

### 5.4 重试与时间上限

建议默认限制：

```text
GUIDED pronunciation retry: 最多 2 次
SUPPORTED answer attempts: 最多 2 次
INDEPENDENT focused retry: 最多 1 次
单个知识点总时间: 最多 8 分钟
完整训练硬停止时间: 60 分钟
```

达到上限时：

1. 记录当前掌握状态；
2. 记录最重要的未掌握点；
3. 安排下一次复习；
4. 进入下一个知识点或结束训练。

## 6. 一小时训练流程

每天只选择少量核心内容，不要求把当天全部术语和问题完整考一遍。

### 6.1 0–15 分钟：GUIDED

- 选择三个核心术语；
- 选择两到三个核心技术句；
- 打开训练手册；
- 完成理解、分段和跟读；
- 每个问题最多纠正一个发音或语法点。

### 6.2 15–35 分钟：SUPPORTED RECALL

- 关闭完整答案；
- 根据关键词回答三个核心问题；
- 每题最多两次尝试；
- 失败时按帮助层级逐步增加支持；
- 仍然无法回答则降级，不继续循环。

### 6.3 35–50 分钟：INDEPENDENT

- 关闭手册和关键词；
- 回答一个综合技术问题；
- 回答一个证据边界或限制问题；
- 使用与手册不同的问法；
- 每题最多一次 focused retry。

### 6.4 50–60 分钟：总结

- 汇总本次达到的最高掌握状态；
- 只记录两个最重要的语言问题；
- 记录需要次日独立复习的问题；
- 达到 60 分钟后必须结束，不继续追加阶段。

## 7. 学习者控制语句

训练 Prompt 应支持以下自然指令：

```text
I need the full answer.
```

切换或降级到 GUIDED。

```text
Give me keywords.
```

切换或降级到 SUPPORTED RECALL。

```text
Test me without hints.
```

进入 INDEPENDENT；从此不能再显示答案或关键词。

```text
I need to step down one level.
```

从 INDEPENDENT 降到 SUPPORTED，或从 SUPPORTED 降到 GUIDED。

```text
Move on.
```

停止当前知识点，记录真实状态并进入下一项；不能伪造 PASS。

```text
Stop the session.
```

立即停止，输出当前真实记录，不追加问题。

## 8. 教练行为规范

教练必须：

- 每次只提出一个问题或一个练习指令；
- 明确当前模式；
- 明确本次是否允许查看手册；
- 一次只纠正一个最重要的问题；
- 优先纠正技术错误和证据夸大；
- 在 GUIDED 中允许示范和跟读；
- 在 SUPPORTED 中只提供当前允许的有限支持；
- 在 INDEPENDENT 中先等待完整尝试，再提供反馈；
- 模式降级后同步降低掌握状态资格；
- 达到重试或时间上限后停止循环；
- 将语音转写仅视为发音线索，不能假装完成了完整语音学评估；
- 只根据实际对话记录掌握状态。

教练禁止：

- 把跟读记录为独立通过；
- 把自己生成的句子当成学习者答案；
- 在 INDEPENDENT 回答前泄露答案；
- 因为学习者看过答案而批评或惩罚学习者；
- 为了得到 PASS 无限要求重复；
- 将百分制分数当作主要学习结果；
- 在 60 分钟后继续自动追加训练。

## 9. 评价维度

每次评价只需要检查四个维度：

1. Technical accuracy：技术结论是否正确；
2. Evidence boundary：是否准确区分已验证与未验证；
3. English clarity：英语是否能够被理解；
4. Independence level：本次使用了何种支持。

掌握状态必须同时参考内容质量和独立程度。

示例：

```text
Technical accuracy: PASS
Evidence boundary: PASS
English clarity: PASS
Independence level: GUIDED
Mastery state: GUIDED_COMPLETE
```

即使前三项都是 PASS，只要看了完整答案，也不能记录为 `INDEPENDENT_PASS`。

## 10. 每次训练记录模板

```text
Technical-English Session Record

Date:
Learning day:
Duration:

Topic 1:
- Mode:
- Support used:
- Attempts:
- Technical accuracy:
- Evidence boundary:
- English clarity:
- Mastery state:
- Next review:

Topic 2:
- Mode:
- Support used:
- Attempts:
- Technical accuracy:
- Evidence boundary:
- English clarity:
- Mastery state:
- Next review:

Topic 3:
- Mode:
- Support used:
- Attempts:
- Technical accuracy:
- Evidence boundary:
- English clarity:
- Mastery state:
- Next review:

Session summary:
- Highest independent result:
- Two priority corrections:
- Review-needed topics:
- Tomorrow's independent recall question:
- Hard stop respected: YES | NO
```

## 11. 未来 Prompt 的强制字段

后续精简版 Prompt 在每个练习项目开始时必须明确：

```text
CURRENT_MODE: GUIDED | SUPPORTED_RECALL | INDEPENDENT
MASTERY_STATE_BEFORE: NOT_STARTED | GUIDED_COMPLETE | SUPPORTED_PASS | INDEPENDENT_PASS
MATERIAL_ACCESS: FULL_ANSWER | KEYWORDS_ONLY | CLOSED
SUPPORT_ALLOWED: <明确列出>
MAX_ATTEMPTS: <数字>
TIMEBOX_MINUTES: <数字>
INDEPENDENT_PASS_ELIGIBLE: YES | NO
```

每次练习结束时必须记录：

```text
MODE_USED:
SUPPORT_ACTUALLY_USED:
RESULT:
MASTERY_STATE_AFTER:
NEXT_ACTION:
```

如果 `MATERIAL_ACCESS` 不是 `CLOSED`，则 `INDEPENDENT_PASS_ELIGIBLE` 必须为 `NO`。

## 12. 最终执行原则

```text
看答案用于建立表达。
有限提示用于重建表达。
无提示回答用于验证掌握。
跨时间迁移用于确认稳定掌握。
```

训练的目标不是尽快获得 PASS，而是清楚知道自己当前在哪个模式、获得了多少支持，以及下一步应该减少哪一种支持。
