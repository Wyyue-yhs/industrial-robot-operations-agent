# W03-D05 并发设计记录骨架

> AI-assisted skeleton。以下内容由学员在关闭 AI 独立阶段填写。

## 1. Protected state

- TODO(learner)：列出共享字段。
- TODO(learner)：写出它们共同表达的复合不变量。
- TODO(learner)：说明公开操作返回时必须成立的关系。

## 2. 锁协议与接口契约

| 公开操作 | 读取的共享状态 | 修改的共享状态 | 临界区开始/结束 | 线性化点 | 锁外动作 |
|---|---|---|---|---|---|
| `enqueue` | TODO | TODO | TODO | TODO | TODO |
| `pop_next` | TODO | TODO | TODO | TODO | TODO |
| `size` | TODO | TODO | TODO | TODO | TODO |

### `size() const noexcept` 决策

- 当前冻结签名：`std::size_t size() const noexcept`。
- TODO(learner)：记录加入同步后对 `noexcept` 契约的判断、依据与限制。
- 未经明确裁决，不擅自改变公开 API。

## 3. Duplicate check 交错表

| 步骤 | producer A | producer B | 共享状态观察 |
|---:|---|---|---|
| 1 | TODO | | TODO |
| 2 | | TODO | TODO |
| 3 | TODO | | TODO |
| 4 | | TODO | TODO |

## 4. Deadlock 与持锁边界审查

- TODO(learner)：列出是否存在多锁，以及统一顺序。
- TODO(learner)：列出禁止在锁内执行的日志、网络、回调、join 或慢操作。
- TODO(learner)：说明软件 mutex 不构成机器人物理安全证明。

## 5. 证据限制

- TODO(learner)：本设计证明什么。
- TODO(learner)：普通测试、ASan、可选 TSan 各自不证明什么。
