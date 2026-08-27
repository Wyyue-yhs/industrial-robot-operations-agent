# 技术英语 60 分钟主训练与分散复习通用方案

## 1. 文档目的

本文档定义一个适用于长期技术学习计划的技术英语时间调度方案，解决以下问题：

- 每个学习日都有新的技术英语内容；
- 旧内容需要通过间隔复习形成长期记忆；
- 复习不能无限挤占当天的新内容；
- 单次训练不能因为重试、发音纠正或 Prompt 状态错误无限延长；
- `STABLE MASTERY` 必须由跨时间证据支持，不能在一次长训练中直接宣布。

本文档不针对某个具体学习日，不包含具体术语、技术答案、测试数量或项目证据。

## 2. 适用范围

本方案适用于：

- 每周七个学习日均包含技术英语的连续学习计划；
- 软件工程、工业 AI、机器人和 Agent 系统相关技术英语；
- 口语问答、技术说明、开发日志、证据边界和面试表达；
- 需要从看答案逐步过渡到独立表达的学习者；
- 使用 AI 口语教练，但要求真实记录独立程度的训练方式。

本方案不负责：

- 决定当天必须学习哪些技术内容；
- 替代当天学习计划和验收标准；
- 提供具体技术问题的标准答案；
- 进行完整语音学或口音诊断；
- 通过延长当天训练来清空所有历史复习积压。

## 3. 与其他文档的关系

模式和掌握状态以[技术英语渐进式掌握与口语训练规范](../week02/W02-D03-technical-English-progressive-mastery-guide.md)为准。

各层职责如下：

```text
当天学习计划
  -> 决定当天主题、技术事实和验收范围

技术英语及口语训练手册
  -> 提供当天术语、参考表达和已验证事实

技术英语渐进式掌握与口语训练规范
  -> 定义 GUIDED、SUPPORTED RECALL、INDEPENDENT 和掌握状态

本文档
  -> 定义每日时间预算、D+1/D+3/D+7 和滚动复习队列

Technical-English Mastery Ledger
  -> 保存每个主题的跨日状态和下次复习时间

每日精简版 Prompt
  -> 执行当天主训练和到期复习
```

发生冲突时：

1. 当天学习计划决定技术范围和硬性验收；
2. 渐进式掌握规范决定模式和状态是否合法；
3. 本文档决定时间和复习调度；
4. Prompt 只能执行规则，不能覆盖前三层。

## 4. 核心术语

### 4.1 Primary Topic

当天最重要的一个技术英语技能簇。它应覆盖当天唯一目标的核心行为、关键区别或证据边界。

Primary Topic 原则上完整经历：

```text
GUIDED
  -> SUPPORTED RECALL
  -> INDEPENDENT
```

每个学习日默认只允许一个 Primary Topic。

### 4.2 Secondary Terms

当天需要理解和发音，但不要求全部进入独立回答的术语或短语。

Secondary Terms 当天可以只达到：

```text
GUIDED COMPLETE
```

后续如果它们成为关键能力，可以升级为新的 Primary Topic。

### 4.3 Review Item

从过去学习日进入复习队列的一个 Primary Topic。一次 Review Item 只允许一道短问题，D+7 可以附带一个追问。

### 4.4 Due Review

按照 D+1、D+3 或 D+7 规则，在当前学习日到期的 Review Item。

### 4.5 Overdue Review

已经到期但由于时间上限、缺席或队列容量未被处理的 Review Item。

### 4.6 Review Backlog

所有仍未完成的 Due Review 和 Overdue Review。积压只允许通过后续时间槽逐步处理，不能通过无限延长单次训练清空。

### 4.7 Study-Day Index

D+1、D+3、D+7 默认使用“已完成的计划学习日序号”，不是自然日差值。

例如学习者暂停一天后继续，下一次完成的计划日仍可以作为 D+1。Ledger 应同时保存计划日编号和实际日期。

## 5. 时间预算

### 5.1 默认预算

```text
Target duration: 60 minutes
Optional extension: 15 minutes
Hard cap: 75 minutes
```

60 分钟包含当天新内容和到期复习，不是在 60 分钟之外再追加所有复习。

### 5.2 标准 60 分钟结构

| 时间 | 阶段 | 目标 |
|---|---|---|
| 0–12 分钟 | Rolling Review | 处理最多三个到期旧主题 |
| 12–30 分钟 | GUIDED | 理解当天 Primary Topic 和少量 Secondary Terms |
| 30–45 分钟 | SUPPORTED RECALL | 使用有限提示重建当天核心表达 |
| 45–55 分钟 | INDEPENDENT | 使用新问法完成独立输出 |
| 55–60 分钟 | Record and Schedule | 更新状态、错误和下次复习 |

### 5.3 没有到期复习时

如果 Rolling Review 少于 12 分钟，剩余时间按以下顺序分配：

1. 增加 INDEPENDENT 场景回答时间；
2. 增加 SUPPORTED RECALL；
3. 增加 GUIDED 发音练习；
4. 不增加当天主题数量。

### 5.4 复习积压较多时

即使积压超过三个项目，Rolling Review 仍不得超过 12 分钟。未处理项目按照优先级顺延。

不能通过以下方式清理积压：

- 压缩当天 Primary Topic 到无法完成独立尝试；
- 把 60 分钟改成无上限训练；
- 每个旧主题重新执行完整 GUIDED 流程；
- 在疲劳状态下连续追加多个独立回答。

### 5.5 可选延长条件

额外 15 分钟仅在同时满足以下条件时启用：

- 学习者明确选择继续；
- 已经开始最后一次独立回答或综合陈述；
- 当前没有 Prompt 协议错误或状态死循环；
- 不是为了纠正同一个发音超过重试上限；
- 不是为了增加新的术语或问题；
- 学习者没有明显疲劳并能够继续准确表达。

### 5.6 禁止延长的情况

- 当前题已经达到重试上限；
- 教练提前泄露答案，导致独立题被污染；
- 教练无法识别学习者回答；
- 学习者要求停止或移动到下一项；
- 训练已经达到 75 分钟；
- 延长目的只是获得一个形式上的 PASS。

到达 75 分钟后必须停止并输出真实记录。

## 6. 当天内容选择

### 6.1 Primary Topic 选择标准

Primary Topic 应同时满足尽可能多的条件：

- 直接支持当天唯一目标；
- 对当天实现或架构解释最重要；
- 能形成一个清晰的问题或场景；
- 包含关键责任边界或证据边界；
- 后续学习日仍会复用；
- 适合在 30 到 90 秒内解释。

### 6.2 Secondary Terms 选择标准

Secondary Terms 应限制为当天最常用的少量术语。默认建议：

```text
3 to 5 terms
```

它们只需要完成：

- 理解；
- 可理解的发音；
- 一句简短含义；
- `GUIDED COMPLETE` 记录。

### 6.3 禁止全量独立考核

如果当天有十个术语和多个架构问题，不应要求全部内容在同一天达到 INDEPENDENT PASS。

当天应记录真实分层结果，例如：

```text
Primary Topic: INDEPENDENT PASS
Secondary Term A: GUIDED COMPLETE
Secondary Term B: GUIDED COMPLETE
Secondary Term C: SUPPORTED PASS
```

## 7. 当天主训练

### 7.1 GUIDED 阶段

建议时长：18 分钟。

目标：

- 理解 Primary Topic；
- 跟读两到三个核心技术句；
- 学习少量 Secondary Terms；
- 确认中文技术含义和证据边界。

限制：

- 每句话最多纠正一个主要发音或语法问题；
- 单个发音最多两次重试；
- 完整答案只在 GUIDED 中显示；
- 完成结果只能是 `GUIDED COMPLETE` 或 `REVIEW_NEEDED`。

### 7.2 SUPPORTED RECALL 阶段

建议时长：15 分钟。

目标：

- 关闭完整答案；
- 根据关键词、句子开头或句子骨架回答；
- 完成两到三个核心问题；
- 判断哪些表达仍依赖支持。

限制：

- 每题最多两次尝试；
- 支持强度必须被记录；
- 两次失败后降级或记录，不继续循环；
- 使用完整答案后结果不能写成 `SUPPORTED PASS`。

### 7.3 INDEPENDENT 阶段

建议时长：10 分钟。

目标：

- 关闭手册和关键词；
- 使用不同问法或新场景；
- 完成一个核心回答；
- 必要时完成一个简短证据边界追问。

限制：

- 当前独立题提出后不能再显示答案或关键词；
- 最多一次 focused retry；
- 被泄露答案的题不能判独立通过；
- 换新问题后才能重新验证；
- 当天最多要求一个 Primary Topic 达到 INDEPENDENT PASS。

### 7.4 Record and Schedule 阶段

建议时长：5 分钟。

必须记录：

- 实际训练时长；
- 当前最高掌握状态；
- 实际使用的支持；
- 最重要的两个错误；
- 当前是否具备独立通过资格；
- D+1、D+3、D+7 的计划；
- 未完成内容和延期原因。

## 8. 分散复习计划

### 8.1 D+1：无提示提取

目的：验证短期记忆是否能够在下一学习日重新提取。

规则：

- 使用不同于手册原句的问法；
- 默认不显示资料；
- 最多 4 分钟；
- 一次主要回答；
- 不重新执行完整 GUIDED；
- 失败时记录并安排降级训练。

### 8.2 D+3：场景迁移

目的：验证学习者是否理解概念，而不是只记住一句话。

规则：

- 使用新的故障、设计或边界场景；
- 不重复 D+1 问题；
- 最多 4 分钟；
- 一次主要回答；
- 重点检查原因、责任边界和证据边界。

### 8.3 D+7：稳定掌握验证

目的：决定是否可以记录 `STABLE MASTERY`。

规则：

- 不提供提示；
- 使用新问法；
- 包含一个主要回答和最多一个追问；
- 最多 4 分钟；
- 必须结合历史独立通过记录判断；
- 单次 D+7 回答不能覆盖缺失的历史证据。

### 8.4 STABLE MASTERY 条件

必须同时满足：

- 至少两次跨时间的 INDEPENDENT PASS；
- 至少一次场景迁移通过；
- D+7 主问题和追问均满足技术与证据边界；
- 当前回答未使用完整答案、关键词或句子骨架；
- 没有未解决的 RETRY。

## 9. 复习模式与当前状态的对应

到期复习不应盲目使用 INDEPENDENT。应根据 Ledger 中的当前状态选择模式。

| 当前状态 | 到期复习模式 | 目标 |
|---|---|---|
| GUIDED COMPLETE | SUPPORTED RECALL | 验证能否减少完整答案依赖 |
| SUPPORTED PASS | INDEPENDENT | 验证能否关闭所有支持 |
| INDEPENDENT PASS | INDEPENDENT | 验证跨时间提取或迁移 |
| STABLE MASTERY | MAINTENANCE CHECK | 低频维护，不进入普通队列 |
| REVIEW_NEEDED | GUIDED 或 SUPPORTED | 修复最重要的阻塞点 |

## 10. 七天滚动队列

### 10.1 第一周示例

以下示例只表示调度关系，不代表具体学习内容：

| 当前学习日 | 当天新主题 | D+1 | D+3 | D+7 |
|---|---|---|---|---|
| Day 1 | P1 | — | — | — |
| Day 2 | P2 | P1 | — | — |
| Day 3 | P3 | P2 | — | — |
| Day 4 | P4 | P3 | P1 | — |
| Day 5 | P5 | P4 | P2 | — |
| Day 6 | P6 | P5 | P3 | — |
| Day 7 | P7 | P6 | P4 | — |

### 10.2 第二周开始

从第二周开始，正常情况下每天可能同时出现：

```text
D-1 topic
D-3 topic
D-7 topic
```

每天仍最多处理三个 Review Item，总复习时长仍最多 12 分钟。

### 10.3 Day 7 不是默认清仓日

如果正式计划在 Day 7 仍有新内容，则 Day 7 继续执行标准每日结构。

Day 7 不能自动变成无限时长的周复习日。周度统计应放在最后 5 分钟，或在满足延长条件时使用可选 15 分钟。

## 11. 队列容量和优先级

### 11.1 每日容量

```text
Maximum review items per day: 3
Maximum time per review item: 4 minutes
Maximum rolling-review time: 12 minutes
```

### 11.2 优先级

当到期项目超过容量时，按以下顺序处理：

1. 上次结果为 RETRY 或 REVIEW_NEEDED 的到期项目；
2. 最早到期且已经 overdue 的项目；
3. 当前到期的 D+1；
4. 当前到期的 D+3；
5. 当前到期的 D+7；
6. 低优先级维护复习。

相同优先级按最早 Source Day 排序。

### 11.3 延期规则

未被选中的项目：

- 保持原阶段；
- 标记 `DEFERRED_BY_CAPACITY`；
- 移动到下一学习日；
- `defer_count` 加一；
- 不能伪造完成记录。

如果同一项目连续延期三次，应在周度统计中标记为调度风险，但仍不能突破 75 分钟硬上限。

## 12. 复习失败处理

### 12.1 D+1 失败

```text
Review result: RETRY
Current usable state: SUPPORTED PASS 或 GUIDED COMPLETE
Next action: 下一学习日安排短 SUPPORTED RECALL
```

不能继续要求当天重复到 PASS。

### 12.2 D+3 失败

如果基本定义仍正确但场景迁移失败：

```text
Base state: 保留历史 INDEPENDENT PASS
Transfer state: TRANSFER_RETRY
Next action: 三个学习日内安排一个新场景
```

如果技术结论本身错误，则按实际情况降为 SUPPORTED PASS 或 REVIEW_NEEDED。

### 12.3 D+7 失败

```text
Stable mastery: NOT_GRANTED
Current state: INDEPENDENT PASS 或更低的真实状态
Next action: 下周安排新的独立验证
```

不能因为之前练习时间很长而授予 STABLE MASTERY。

### 12.4 复习时请求完整答案

如果学习者在复习中请求完整答案：

- 当前 Review Item 切换为 GUIDED；
- 当前独立验证失效；
- 可以完成理解和跟读；
- 必须安排新的问题进行后续独立验证。

## 13. 跨周机制

### 13.1 D+7 跨周

第一周某学习日的 Primary Topic，通常在下一周同一序号附近进入 D+7。

跨周不会改变当天新主题的优先地位。D+7 仍只能占用 Rolling Review 时间槽。

### 13.2 稳定掌握后的维护

获得 STABLE MASTERY 后：

- 从普通 D+1/D+3/D+7 队列移除；
- 进入低频维护队列；
- 可以在月度复盘、面试模拟或相关新主题中重新验证；
- 发现明显遗忘时重新进入普通队列。

### 13.3 周度统计

每七个计划学习日结束时统计：

- 新增 Primary Topics；
- GUIDED COMPLETE 数量；
- SUPPORTED PASS 数量；
- INDEPENDENT PASS 数量；
- STABLE MASTERY 数量；
- RETRY 和 REVIEW_NEEDED 数量；
- overdue 项目；
- 被容量延期三次以上的项目；
- 平均实际训练时长；
- 超过 60 分钟和 75 分钟的次数。

周度统计用于调整后续题目数量，不用于伪造掌握状态。

## 14. Mastery Ledger 接口

每个 Primary Topic 至少保存以下字段：

```text
topic_id:
topic_name:
source_learning_day:
source_date:
priority: PRIMARY | SECONDARY
current_mastery_state:
last_training_mode:
last_result:
support_used:
independent_pass_count:
transfer_result:
stable_mastery: YES | NO
d_plus_1_due:
d_plus_1_result:
d_plus_3_due:
d_plus_3_result:
d_plus_7_due:
d_plus_7_result:
next_review_learning_day:
last_review_date:
defer_count:
priority_correction:
notes:
```

### 14.1 状态更新原则

- 只根据实际训练事件更新；
- 跟读不能增加 independent pass count；
- 使用关键词的回答不能记为 INDEPENDENT；
- 被教练提前泄露答案的回答不能作为独立证据；
- 延期只更新时间，不改变掌握状态；
- STABLE MASTERY 必须满足跨时间条件。

## 15. 每日调度输入

每日精简版 Prompt 启动时，应获得：

```text
CURRENT_LEARNING_DAY:
CURRENT_DATE:
TIME_TARGET_MINUTES: 60
OPTIONAL_EXTENSION_MINUTES: 15
HARD_CAP_MINUTES: 75

PRIMARY_TOPIC:
SECONDARY_TERMS:
CURRENT_TOPIC_STATE:

DUE_D_PLUS_1:
DUE_D_PLUS_3:
DUE_D_PLUS_7:
OVERDUE_REVIEWS:
REVIEW_CAPACITY: 3
```

缺少 Ledger 时：

- 当天主训练仍可进行；
- 旧内容复习标记 `NOT_SCHEDULED`；
- 不能根据记忆编造历史 PASS；
- 训练结束时创建待补充记录。

## 16. 每日训练输出

训练结束时必须输出：

```text
Technical-English Daily Result

Learning day:
Actual duration:
Optional extension used: YES | NO
Hard cap respected: YES | NO

Primary topic:
Mode reached:
Mastery state before:
Mastery state after:
Support used:
Independent pass eligible: YES | NO

Review results:
- D+1:
- D+3:
- D+7:
- Overdue:

Priority corrections:
Review-needed topics:
Deferred-by-capacity topics:
Next scheduled reviews:
```

## 17. 学习者控制语句

调度 Prompt 应识别：

```text
Start today's session.
```

开始 Rolling Review，然后进入当天主训练。

```text
Give me the full answer.
```

切换到 GUIDED，并更新独立资格。

```text
Give me keywords.
```

切换到 SUPPORTED RECALL。

```text
Test me without hints.
```

进入或重新安排 INDEPENDENT。

```text
Move on.
```

保存当前真实状态并进入下一项，不伪造 PASS。

```text
Skip this review.
```

记录为 `DEFERRED_BY_LEARNER`，进入下一个到期项目。

```text
Stop the session.
```

立即停止并输出当前真实记录。

```text
Use the optional extension.
```

仅在满足延长条件时启用额外 15 分钟。

## 18. 教练调度规则

教练必须：

- 在开始时说明当天 Primary Topic 和到期复习数量；
- 先处理最多三个到期复习；
- 每个复习项目只问一个问题；
- 复习失败后记录，不重新开启完整课程；
- 当天只选择一个 Primary Topic；
- 每次只给一个问题或指令；
- 记录实际使用的支持；
- 根据支持强度决定掌握状态资格；
- 在 55 分钟附近开始收尾；
- 60 分钟后只允许满足条件的延长；
- 75 分钟时无条件停止；
- 将未完成内容排入 Ledger，而不是继续追问。

教练禁止：

- 为清空 Review Backlog 延长训练；
- 把所有 Secondary Terms 变成独立考题；
- 在复习中反复纠正同一发音；
- 让学习者为了 PASS 无限重复；
- 把 GUIDED 跟读记成独立通过；
- 从 Source Day 推断并不存在的测试结果；
- 在没有跨时间证据时授予 STABLE MASTERY；
- 忽略学习者的停止或跳过指令。

## 19. 异常和恢复

### 19.1 Prompt 死循环

如果同一问题出现以下任一情况，应立即停止当前题：

- 超过模式规定的尝试次数；
- 教练重复相同反馈两次；
- 学习者已经请求移动到下一项；
- 教练无法识别已经存在的学习者回答；
- 教练自己的答案被误当成学习者答案。

记录：

```text
Result: REVIEW_NEEDED
Reason: PROTOCOL_LOOP
Next action: defer or replace the item
```

### 19.2 答案提前泄露

```text
Independent eligibility: NO
Reason: ANSWER_EXPOSED
Current activity: may continue as GUIDED
Required later action: replacement independent question
```

### 19.3 时间状态不可靠

如果教练无法可靠知道已经使用的时间：

- 使用学习者提供的时间；
- 如果学习者也无法确认，则按阶段预算保守结束；
- 不声称精确计时已经验证；
- 不能因为无法计时而无限继续。

## 20. 实施顺序

未来构建精简版 Prompt 时按以下顺序：

1. 建立 Mastery Ledger；
2. 创建通用 compact controller；
3. 定义 Rolling Review 卡；
4. 定义 GUIDED 卡；
5. 定义 SUPPORTED RECALL 卡；
6. 定义 INDEPENDENT ask-only 卡；
7. 定义延后提供的 evaluation 卡；
8. 定义 Daily Result 输出；
9. 定义 compact recovery；
10. 使用无答案、答案泄露、复习积压和 75 分钟停止场景进行回归验证。

## 21. 最终执行原则

```text
每天只深练一个核心主题。
旧内容只占固定复习时间槽。
当天独立通过不等于稳定掌握。
稳定掌握必须跨时间验证。
积压通过调度解决，不通过延长解决。
状态通过证据更新，不通过期望更新。
```

本方案的目标不是让每天的任务全部变成 PASS，而是在固定时间内持续推进新内容，同时让最重要的技术表达逐步进入长期、可迁移的独立能力。
