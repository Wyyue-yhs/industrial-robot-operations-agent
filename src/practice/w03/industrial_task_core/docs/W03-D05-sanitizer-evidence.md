# W03-D05 Sanitizer evidence 骨架

> AI-assisted skeleton。ASan 与 TSan 必须独立构建、独立运行、独立记录。

## ASan 受控故障版

- 源文件：`experiments/asan_lab.cpp`
- 构建命令：TODO(learner)
- 故障宏：`INDUSTRIAL_INJECT_ASAN_FAULT`
- 预期：非零退出并包含预设地址错误线索
- 实际退出状态：PENDING
- 原始报告路径/摘要：PENDING
- 证明范围与限制：TODO(learner)

## ASan 修复版

- 构建命令：TODO(learner)
- 实际退出状态：PENDING
- ASan 报告：PENDING
- 全量回归范围：PENDING
- 证明范围与限制：TODO(learner)

## 可选 TSan 独立构建

- 是否为今日硬性项：否；未运行保持 PENDING
- 构建命令：TODO(learner)
- 实际退出状态：PENDING
- 报告：PENDING
- 限制：不得与 ASan 混构建；无报告不证明所有调度无 race。

## 证据裁决

| 维度 | 主体 | 来源 | 状态 | 能证明什么 | 不能证明什么 |
|---|---|---|---|---|---|
| 普通业务测试 | learner | PENDING | P | TODO | TODO |
| ASan fault | learner | PENDING | P | TODO | 不证明无 data race |
| ASan fixed | learner | PENDING | P | TODO | 不证明业务不变量正确 |
| TSan（可选） | learner | PENDING | P | TODO | 不证明无 deadlock |
