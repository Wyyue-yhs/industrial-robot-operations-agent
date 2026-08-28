# W03-D04 TaskStatus 状态图

## 冻结状态集合

```text
pending, running, succeeded, failed, cancelled
```

## 白名单转换图

```mermaid
stateDiagram-v2
    [*] --> pending
    pending --> running
    pending --> cancelled
    running --> succeeded
    running --> failed
    running --> cancelled
    succeeded --> [*]
    failed --> [*]
    cancelled --> [*]
```

## 转换契约

| 当前状态 | 允许的下一状态 |
|---|---|
| `pending` | `running`, `cancelled` |
| `running` | `succeeded`, `failed`, `cancelled` |
| `succeeded` | 无 |
| `failed` | 无 |
| `cancelled` | 无 |

- 白名单未列出的转换默认拒绝。
- 相同状态转换默认拒绝，不采用隐式幂等语义。
- 非法转换抛出 `std::logic_error`，并保持原状态不变。
- 三个终态不可逆；15 种终态到任意状态的组合由
  `core.state_terminals_closed` 验证。

## 安全边界

该状态机只表达进程内软件任务状态，不代表急停、PLC 联锁、制动器、
安全门或物理能量状态。真实设备安全依赖独立安全链和现场验收。
