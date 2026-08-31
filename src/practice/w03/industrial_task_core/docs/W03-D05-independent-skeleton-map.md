# W03-D05 独立实现骨架对照表

> 主体：AI-assisted skeleton。本文和所列新增文件只冻结范围、文件职责与接口，不包含学员独立实现答案。

| 独立实现内容 | 交付文件 | 对应今日知识单元 | 对应关卡 / 微课堂 | 学员应在此文件完成什么 | 允许预填内容 | 禁止预填内容 |
|---|---|---|---|---|---|---|
| 为 D04 `TaskQueue` 增加并发保护 | `include/industrial/task_queue.hpp`、`src/task_queue.cpp` | 单元 02、03、04、07、08 | data race；RAII 锁；复合不变量；死锁；持锁边界 | 独立决定受保护状态、同步协议、临界区、提交与锁外边界 | 正式冻结接口、必要 `<mutex>`、设计 TODO | 完整 mutex 成员答案、完整锁放置、完整事务/回滚实现 |
| 并发生产 Gate | `tests/d05_concurrency_tests.cpp` 的 `test_concurrent_producers()` | 单元 01、05 | thread/join；确定性生产测试 | 按正式题面完成线程输入、等待和确定性验收 | 必要 thread/vector/异常头文件、场景入口 | 完整 producer 循环、ID 分区代码、最终断言答案 |
| 并发消费 Gate | `tests/d05_concurrency_tests.cpp` 的 `test_concurrent_consumers()` | 单元 01、04、06 | 原子 pop；线程局部结果；total/unique/empty | 按正式题面完成预装、消费、汇总和验收 | 必要 optional/set/vector/thread 头文件、场景入口 | 完整 consumer 循环、合并方案和三联 oracle 代码 |
| 无锁错误交错与锁范围记录 | `docs/W03-D05-concurrency-design.md` | 单元 02、04、07、08 | lost update；check-then-act；锁顺序；慢操作隔离 | 画出交错，列 protected state、线性化点和禁止锁内动作 | 表格与问题模板 | 已填写的正确锁设计答案 |
| ASan fault/fixed 实验 | `experiments/asan_lab.cpp` | 单元 10 | ASan 修复版；宏控制 fault/fixed；证据矩阵 | 独立实现一个受控越界和对应修复路径 | 必要 array/cstddef/include、故障宏结构、明确失败占位 | 具体越界语句、完整修复实现、伪造 ASan 输出 |
| GDB 原始记录 | `docs/W03-D05-gdb-plan.md` | 单元 09 | break/run/bt/frame/print | 填写实际版本、命令、断点、栈帧和变量观察 | 原始记录模板 | 预填虚假运行输出或把计划标 R |
| Sanitizer evidence | `docs/W03-D05-sanitizer-evidence.md` | 单元 10 | fault/fixed；ASan/TSan 分工 | 填入实际命令、报告、退出码、主体和限制 | evidence 表格 | 预填 PASS、混合 ASan/TSan、用 ASan 证明无 race |
| 日终记录 | `docs/W03-D05-daily-log.md` | 全日 | 证据与复盘 | 记录独立时间、查询、AI 边界、失败与下一步 | 日志字段 | 把未完成或 AI-assisted 内容写成 learner 独立完成 |

## 当前冻结接口提醒

```text
enqueue(Task task)
optional<Task> pop_next()
size() const noexcept
```

`size() const noexcept` 与同步操作潜在异常之间的契约需要学员依据正式材料记录设计判断；骨架不擅自更改公开签名。

## 关闭 AI 起点

学员确认本表、骨架文件和正式验收条件后进入关闭 AI 时间块。此后 Codex 停止创建、补全或改写独立实现代码，直到 raw 实现冻结或学员明确结束独立阶段。
