# W01-D02 知识点技术汇总

> 主题：Enum、dataclass、输入校验、不可变状态转换、时间与序列化
>
> 对应实现：`src/industrial_task_service/domain.py`
>
> 对应测试：`tests/test_domain.py`
>
> 扩展练习：机器人维护窗口领域模型

---

## 1. 今天最终学会了什么

W01-D02 的核心不是单独记住几个 Python 语法，而是学会建立一条完整、可信的领域数据处理链：

```text
外部字典
  ↓ 检查必需字段
解析 UUID / Enum / datetime / int
  ↓ 执行业务校验
创建不可变 InspectionTask
  ↓ 按状态白名单转换
返回新任务 + TaskEvent
  ↓ 序列化
生成 JSON-friendly 字典
```

这条链路解决了五个问题：

1. 外部输入不可信，必须在系统边界解析和校验。
2. 领域内部不能到处使用容易拼错的裸字符串。
3. 已创建对象必须始终满足业务规则。
4. 状态变化需要受控，并留下事件记录。
5. UUID、Enum、datetime 不能直接当作普通 JSON 数据输出。

---

## 2. 最终领域契约

### 2.1 输入

`parse_inspection_task(payload, created_at)` 接收：

```python
payload: Mapping[str, object]
created_at: datetime
```

`payload` 必须包含：

| 字段 | 外部输入类型 | 解析后的领域类型 | 规则 |
|---|---|---|---|
| `task_id` | `str` | `UUID` | 必须是合法 UUID 字符串 |
| `workstation_id` | `str` | `str` | 去掉首尾空格后不能为空 |
| `deadline` | ISO-8601 `str` | aware `datetime` | 必须晚于 `created_at` |
| `priority` | `str` | `Priority` | 必须是枚举允许值 |
| `retry_limit` | `int` | `int` | 只能是 0～3，bool 不允许 |

`created_at` 必须是 timezone-aware datetime。

### 2.2 输出

解析成功后返回：

```python
InspectionTask(
    task_id=UUID(...),
    workstation_id="ST-07",
    priority=Priority.HIGH,
    retry_limit=2,
    created_at=...,
    deadline=...,
    status=TaskStatus.PENDING,
)
```

新任务始终从 `PENDING` 开始。外部输入不能指定一个任务直接从 `RUNNING` 或 `COMPLETED` 开始。

### 2.3 状态转换规则

| 当前状态 | 允许到达 |
|---|---|
| `PENDING` | `APPROVED`、`CANCELLED` |
| `APPROVED` | `RUNNING`、`CANCELLED` |
| `RUNNING` | `COMPLETED`、`FAILED`、`CANCELLED` |
| `COMPLETED` | 无，终态 |
| `FAILED` | 无，终态 |
| `CANCELLED` | 无，终态 |

合法转换返回：

```python
(new_task, event)
```

原任务不被修改。

---

## 3. Enum：把有限状态变成受控类型

### 3.1 技术定义

`Enum` 表示一组名称固定、取值有限的常量成员。

```python
class TaskStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
```

业务代码使用：

```python
TaskStatus.PENDING
```

外部字符串值使用：

```python
TaskStatus.PENDING.value  # "pending"
```

### 3.2 大白话解释

如果状态只允许几个固定值，就不应该让任何人随便写字符串。

```python
status = "pendding"  # 拼写错误，普通字符串不会主动阻止
```

使用 Enum 后：

```python
status = TaskStatus.PENDING
```

IDE 能补全，代码含义更清楚，状态集合也集中管理。

### 3.3 Java 对照

Python：

```python
class Priority(str, Enum):
    LOW = "low"
    HIGH = "high"
```

Java：

```java
enum Priority {
    LOW,
    HIGH
}
```

Python 的枚举成员还可以携带专门用于外部接口的字符串 `.value`。

### 3.4 `@unique` 的作用

扩展练习使用了：

```python
from enum import Enum, unique

@unique
class WindowStatus(str, Enum):
    SCHEDULED = "scheduled"
    ACTIVE = "active"
```

`@unique` 会在 Enum 类创建时检查：不同成员是否意外使用了相同的值。

错误示例：

```python
@unique
class Status(str, Enum):
    READY = "ready"
    WAITING = "ready"
```

导入这个模块时就会抛出 `ValueError`。

注意：

- `@unique` 保证的是枚举成员的 `.value` 不重复。
- 它不会生成 UUID。
- 它不是数据库唯一约束。
- 如果不使用 `@unique`，重复值通常会形成枚举别名。

### 3.5 为什么解析 Enum 要使用 `try/except`

```python
def required_priority(raw: object) -> Priority:
    if not isinstance(raw, str):
        raise ValueError("priority must be a string")
    try:
        return Priority(raw.strip().lower())
    except ValueError as exc:
        raise ValueError("priority has an unsupported value") from exc
```

`Priority(...)` 是按 `.value` 查找枚举成员：

```python
Priority("high")  # Priority.HIGH
Priority("urgent")  # 抛出 ValueError
```

`try/except` 的目的不是“这行代码看起来危险”，而是这行代码存在一个预期内的失败分支：外部值可能不属于合法枚举。

捕获后重新抛出异常有两个好处：

1. 给调用者更清楚、符合业务语境的错误消息。
2. 使用 `from exc` 保留原始异常原因，便于排查。

这与 Java 中捕获并转换异常相似：

```java
try {
    return Priority.valueOf(raw);
} catch (IllegalArgumentException ex) {
    throw new ValidationException("unsupported priority", ex);
}
```

### 3.6 什么时候用普通常量而不是 Enum

适合 Enum：

- 值的集合有限且稳定。
- 值代表业务状态、级别或类别。
- 非法值必须被拒绝。
- 需要状态比较、分支判断或序列化。

适合普通常量：

- 只有一个独立配置值。
- 值不构成一组互斥选项。
- 只是算法参数或默认设置。

```python
MAX_RETRIES = 3
DEFAULT_TIMEOUT_SECONDS = 30
```

---

## 4. `isinstance()`：运行时类型检查

### 4.1 基本形式

```python
isinstance(对象, 类型)
```

返回 `True` 或 `False`：

```python
isinstance("high", str)   # True
isinstance(3, int)        # True
isinstance(uuid4(), UUID) # True
```

### 4.2 `if not isinstance(raw, str)` 的含义

```python
if not isinstance(raw, str):
    raise ValueError("priority must be a string")
```

逐段解释：

1. `isinstance(raw, str)`：检查 `raw` 是不是字符串。
2. `not`：把结果取反。
3. 如果不是字符串，就进入 `if` 并抛出异常。

相当于 Java：

```java
if (!(raw instanceof String)) {
    throw new IllegalArgumentException(...);
}
```

### 4.3 为什么 UUID 错误消息写字段语义

```python
if not isinstance(raw, str):
    raise ValueError(f"{field_name} must be a UUID string")
```

这里只检查出“不是 str”，但错误消息写的是“必须是 UUID 字符串”，因为调用者关心的是字段契约，不只是 Python 底层类型。

例如：

```text
task_id must be a UUID string
```

比下面的信息更有业务上下文：

```text
raw must be a string
```

`raw` 只是函数内部变量名，调用者真正提交的是 `task_id`。

### 4.4 `bool` 是 `int` 的子类

这是 D02 的重要边界情况：

```python
isinstance(True, int)  # True
```

所以不能只写：

```python
if not isinstance(value, int):
    ...
```

当前实现使用：

```python
if type(value) is not int or not 0 <= value <= 3:
    raise ValueError("retry_limit must be 0..3")
```

这样 `True` 和 `False` 会被拒绝。

另一种清楚的写法是：

```python
if isinstance(value, bool) or not isinstance(value, int):
    ...
```

---

## 5. dataclass：领域数据对象

### 5.1 技术定义

`@dataclass` 根据类型标注自动生成常用方法，例如：

- `__init__`
- `__repr__`
- `__eq__`

```python
@dataclass
class Coordinate:
    x: int
    y: int
```

不需要手写构造器，就可以：

```python
point = Coordinate(1, 2)
```

### 5.2 Java 对照

它接近 Java 中只保存数据的 POJO、record，或者使用 Lombok `@Data` 的类。

但 Python 类型标注默认不会自动执行运行时校验：

```python
Coordinate("wrong", 2)
```

是否拒绝这种输入，需要自己在 `__post_init__()` 校验，或者在系统边界使用 Pydantic。

### 5.3 `frozen=True`

```python
@dataclass(frozen=True)
class InspectionTask:
    ...
```

`frozen=True` 表示对象创建后，字段不能通过普通赋值修改：

```python
task.status = TaskStatus.RUNNING
```

会抛出 `FrozenInstanceError`。

大白话：这个对象像一张已经签字的业务记录，不能直接拿橡皮修改；状态变化时要创建一张新记录。

Java 对照：

- 类似字段为 `final` 的不可变对象。
- 类似 Java record 的不可变使用方式。

### 5.4 `replace()`：创建修改后的新对象

```python
updated = replace(self, status=target)
```

它会：

1. 复制 `self` 的所有字段。
2. 只用 `target` 覆盖 `status`。
3. 返回新的 `InspectionTask`。
4. 不修改原来的 `self`。

所以：

```python
original.status is TaskStatus.PENDING
updated.status is TaskStatus.APPROVED
```

两者可以同时成立。

### 5.5 `default_factory=uuid4`

```python
task_id: UUID = field(default_factory=uuid4)
```

每创建一个实例，dataclass 都会重新调用 `uuid4()`：

```python
first = InspectionTask(...)
second = InspectionTask(...)
first.task_id != second.task_id
```

不能写成：

```python
task_id: UUID = uuid4()
```

因为类定义时只执行一次，可能导致多个实例共享同一个默认值。

### 5.6 `__post_init__()` 的职责

dataclass 自动生成的 `__init__()` 给字段赋值后，会自动调用：

```python
def __post_init__(self) -> None:
    ...
```

`InspectionTask.__post_init__()` 当前负责：

- 拒绝空工作站。
- 校验 `retry_limit`。
- 校验 `created_at` 和 `deadline` 都是 aware datetime。
- 校验 `deadline > created_at`。

边界解析函数负责把原始数据转换成正确类型；`__post_init__()` 负责保证领域对象自身不会处于非法状态。

### 5.7 为什么 `route.active = False` 报错

```python
@dataclass(frozen=True)
class Route:
    stations: tuple[str, ...]
    active: bool = True
```

因为 `frozen=True` 禁止重新赋值。

正确的不可变更新方式：

```python
new_route = replace(route, active=False)
```

此时：

```python
route.active      # True
new_route.active  # False
```

---

## 6. tuple：有顺序的不可变序列

### 6.1 基本用法

```python
stations = ("A", "B", "C")
```

特点：

- 有顺序。
- 可以重复。
- 可以按索引访问。
- 创建后不能增加、删除或替换元素。

```python
stations[0]  # "A"
```

### 6.2 类型标注

```python
stations: tuple[str, ...]
```

表示一个长度不固定、所有元素都是 `str` 的 tuple。

```python
point: tuple[int, int]
```

表示固定两个整数。

### 6.3 单元素 tuple

```python
one = ("A",)
```

逗号才是创建单元素 tuple 的关键：

```python
("A")   # str
("A",)  # tuple
```

### 6.4 与 Java 的区别

Java 标准库没有完全对应的内置 tuple。常见替代包括：

- record
- 不可变 List
- 专门的数据类

Python tuple 更轻量，适合表示不会变化的一组有序值。

---

## 7. 必需字段检查：集合差集

```python
REQUIRED = {
    "task_id",
    "workstation_id",
    "priority",
    "retry_limit",
    "deadline",
}

def missing_fields(payload: Mapping[str, object]) -> list[str]:
    return sorted(REQUIRED.difference(payload))
```

### 7.1 执行过程

假设：

```python
payload = {
    "task_id": "...",
    "priority": "high",
}
```

`Mapping` 被迭代时得到的是键，因此：

```python
REQUIRED.difference(payload)
```

含义是：

> REQUIRED 中存在，但 payload 的键中不存在的字段。

最后 `sorted(...)` 把 set 转成顺序稳定的 list，方便：

- 输出稳定的错误消息。
- 编写确定性测试。
- 人类阅读。

### 7.2 与 D01 的联系

D01 中已经接触过“复制输入、不修改原数据”和集合/映射处理。D02 将这种思想用于系统边界校验：

- 只读取 `payload`。
- 找出缺失字段。
- 创建新的领域对象。
- 不给原始输入增加、删除或改写字段。

---

## 8. aware datetime、UTC 和 ISO-8601

### 8.1 这一单元真正要解决的问题

这一节不是只教几个 datetime 方法，而是要解决：

> 不同地区、不同设备、不同服务传来的时间，如何表示同一个真实时刻，并且能够可靠比较？

### 8.2 naive 与 aware datetime

naive：

```python
datetime(2026, 7, 28, 9, 0)
```

它只有“9 点”，不知道是北京、东京还是 UTC。

aware：

```python
datetime.fromisoformat("2026-07-28T17:00:00+08:00")
```

`+08:00` 明确给出了相对 UTC 的偏移量。

检查 aware 的完整方式：

```python
if value.tzinfo is None or value.utcoffset() is None:
    raise ValueError(...)
```

### 8.3 为什么统一转 UTC

下面两个字符串表示同一个真实时刻：

```text
2026-07-28T17:00:00+08:00
2026-07-28T09:00:00+00:00
```

统一转换：

```python
value.astimezone(timezone.utc)
```

好处：

- 跨地区比较不容易出错。
- 日志和事件顺序统一。
- JSON 输出格式稳定。

### 8.4 ISO-8601

解析：

```python
value = datetime.fromisoformat(raw)
```

输出：

```python
value.isoformat()
```

典型结果：

```text
2026-07-28T09:00:00+00:00
```

### 8.5 D02 的时间顺序规则

创建任务：

```text
deadline > created_at
```

状态事件：

```text
occurred_at >= created_at
```

注意边界符号：

- deadline 不能等于 created_at，所以使用 `>`。
- occurred_at 可以等于 created_at，所以拒绝条件是 `<`。

---

## 9. 状态转换与 TaskEvent

### 9.1 `transition_to()` 的目的

这个方法不是简单地“修改 status”，而是执行一次受控的业务动作：

```python
updated, event = task.transition_to(
    TaskStatus.APPROVED,
    occurred_at,
)
```

它负责：

1. 查询当前状态允许到哪些目标状态。
2. 拒绝非法转换。
3. 校验事件时间。
4. 创建状态已变化的新任务。
5. 创建描述这次变化的事件。
6. 返回 `(new_task, event)`。

### 9.2 为什么需要 TaskEvent

如果只返回新任务，只能看到：

```text
现在是 APPROVED
```

有了事件后，还能知道：

```text
哪个任务
从什么状态
变成什么状态
何时发生
事件本身的唯一 ID
```

这对工业系统非常重要：

- 审计。
- 故障追踪。
- 日志。
- 消息发布。
- Agent 后续决策。

### 9.3 创建事件时各字段从哪里来

```python
TaskEvent(
    self.task_id,   # 哪个任务
    self.status,    # 转换前状态
    target,         # 转换后状态
    occurred_at,    # 发生时间
)
```

`event_id` 没有手动传入，因为 `default_factory=uuid4` 自动生成。

### 9.4 为什么终态不能重新开始

终态的允许目标集合为空：

```python
TaskStatus.COMPLETED: frozenset()
```

所以：

```python
ALLOWED.get(TaskStatus.COMPLETED, frozenset())
```

得到空集合，任何 `target` 都不在其中，转换会被拒绝。

---

## 10. 序列化：从领域对象到 JSON-friendly 字典

### 10.1 为什么不能直接输出领域对象

领域对象中包含：

- `UUID`
- `Enum`
- `datetime`

这些类型不是接口契约所期望的普通 JSON 值。

### 10.2 转换规则

| Python 领域类型 | 输出方式 | JSON-friendly 结果 |
|---|---|---|
| `UUID` | `str(value)` | 字符串 |
| `Enum` | `value.value` | 字符串 |
| `datetime` | UTC + `.isoformat()` | ISO-8601 字符串 |
| `int` | 原样输出 | 数字 |

`task_to_dict()` 负责输出任务固定字段。

`event_to_dict()` 负责输出事件固定字段。

### 10.3 为什么序列化函数顶格写

```python
def task_to_dict(task: InspectionTask) -> dict[str, object]:
    ...
```

它是模块级函数，不属于某一个 `InspectionTask` 实例，因此顶格写。

而：

```python
class InspectionTask:
    def transition_to(self, ...):
        ...
```

`transition_to()` 需要读取 `self.status`、`self.task_id` 等实例状态，所以它属于类，必须缩进到类体中。

判断原则：

- 需要 `self` 并负责对象自身行为：实例方法。
- 只是把一个对象转换成另一种表示：通常可以是模块级函数。

---

## 11. Pydantic、Schema 与领域模型

### 11.1 Pydantic 是什么

Pydantic 是一个 Python 数据解析与校验库。它可以根据类型标注：

- 解析外部输入。
- 校验字段。
- 生成结构化错误。
- 创建 API Schema。

### 11.2 Schema 是什么

Schema 不是某个具体库，而是“外部数据长什么样”的结构契约。

例如：

```text
priority 必须是字符串
retry_limit 必须是整数
deadline 必须是时间文本
```

Pydantic 是实现 Schema 校验的一种工具。

### 11.3 职责边界

| 层 | 负责什么 |
|---|---|
| Pydantic Schema | 外部字段的形状、类型、基础格式、错误报告 |
| 领域模型 | 业务不变量、状态机、不可变更新、领域事件 |

例如：

- “retry_limit 是整数”更接近 Schema 校验。
- “deadline 必须晚于 created_at”是跨字段业务规则。
- “COMPLETED 不能回到 RUNNING”是领域状态机规则。

当前正式实现使用手写的 `parse_inspection_task()` 完成边界解析，没有要求提前安装 Pydantic；但职责划分思想相同。

### 11.4 这一节真正要学会什么

不是记住 Pydantic 的某个 API，而是理解：

> 外部输入模型和内部领域模型可以相互配合，但不能把所有业务规则都塞进接口 Schema，也不能让原始字典直接进入领域核心。

---

## 12. unittest 中容易误解的地方

### 12.1 为什么 `print(self.assertEqual(...))` 输出 `None`

```python
print(self.assertEqual(actual, expected))
```

断言成功时，`assertEqual()` 不返回比较结果，而是返回 `None`。

所以看到：

```text
None
```

并不表示相等结果是 None，而是表示断言没有抛异常。

正确用法：

```python
self.assertEqual(actual, expected)
```

如果希望观察值：

```python
print(actual)
self.assertEqual(actual, expected)
```

### 12.2 `==` 与 `is`

```python
first == second
```

比较值是否相等。

```python
first is second
```

比较是否为内存中的同一个对象。

Enum 成员是单例，适合：

```python
self.assertIs(task.status, TaskStatus.PENDING)
```

UUID、dataclass 等通常使用值比较：

```python
self.assertEqual(event.task_id, task.task_id)
```

---

## 13. PyCharm、WSL 与运行路径问题

### 13.1 `.py.py` 问题

如果 Windows 隐藏了已知文件扩展名，在文件名中手动输入 `.py`，IDE 又自动补充 `.py`，实际文件可能变成：

```text
enum_simple.py.py
```

终端运行 `enum_simple.py` 时就会提示文件不存在。

排查原则：

- IDE 中看到的标签名不一定等于磁盘真实文件名。
- 使用文件搜索确认实际路径和扩展名。

### 13.2 为什么 PyCharm 生成 `/tmp/...` 路径后找不到文件

报错中的：

```text
/tmp/xxxx/src/practice/...
```

说明运行配置使用了临时映射路径，但脚本没有正确同步到该路径。

解释器和运行配置不是同一个概念：

- Project Interpreter：项目默认使用哪个 Python。
- Run Configuration：运行哪个脚本、工作目录、环境变量和路径映射。

项目配置正确后，通常不需要每新增一个文件就重配解释器；新文件可以继承项目默认 WSL 解释器。旧的错误运行配置可以继续指向失效的临时路径。

### 13.3 模块运行与直接文件运行

练习目录中存在：

```text
json.py
datetime.py
```

直接运行同目录脚本时，它们可能遮蔽 Python 标准库 `json` 和 `datetime`。

因此综合练习采用从项目根目录按模块运行更可靠：

```bash
PYTHONPATH=src python3 -m practice.w01_day02.day02_homework
```

长期建议：练习文件不要直接命名为标准库模块名，例如：

- `json_practice.py`
- `datetime_practice.py`

---

## 14. 最终代码的数据流

### 14.1 解析阶段

```text
parse_inspection_task(payload, created_at)
  ├─ missing_fields(payload)
  ├─ required_task_id(...)
  ├─ required_workstation_id(...)
  ├─ required_priority(...)
  ├─ required_retry(...)
  ├─ required_deadline(...)
  └─ InspectionTask(...)
       └─ __post_init__()
```

### 14.2 状态转换阶段

```text
task.transition_to(target, occurred_at)
  ├─ 查 ALLOWED 白名单
  ├─ 校验 occurred_at
  ├─ replace(self, status=target)
  ├─ 创建 TaskEvent
  └─ 返回 (updated, event)
```

### 14.3 输出阶段

```text
InspectionTask ──task_to_dict()──> JSON-friendly dict
TaskEvent      ──event_to_dict()─> JSON-friendly dict
```

---

## 15. 8 个固定测试分别证明了什么

| 测试 | 证明的规则 |
|---|---|
| `test_fixed_payload_and_serialization` | 固定输入解析正确、不修改输入、序列化字段和值准确 |
| `test_default_task_ids_are_unique` | `default_factory=uuid4` 每次生成不同任务 ID |
| `test_retry_boundaries_zero_and_three` | 0 和 3 是合法边界 |
| `test_blank_and_missing_workstation_are_rejected` | 空工作站和缺失字段被拒绝 |
| `test_invalid_retry_and_priority_are_rejected` | bool、越界整数和非法枚举被拒绝 |
| `test_naive_and_non_future_deadlines_are_rejected` | 时间必须 aware，deadline 必须在未来 |
| `test_legal_transition_creates_event` | 合法转换返回新任务与正确事件 |
| `test_terminal_state_cannot_restart` | 终态不能重新转换 |

最终验证：

- W01-D02 固定测试：8/8 通过。
- D01 + D02 全量回归：14/14 通过。
- 维护窗口综合练习：6/6 通过。

---

## 16. 当前实现中值得继续改进的点

以下内容不影响已经通过的 D02 固定验收，但适合后续重构时处理。

### 16.1 缺失字段错误可以包含字段名

当前：

```python
raise ValueError("missing fields")
```

可以改进为：

```python
raise ValueError(f"missing fields: {', '.join(fields)}")
```

### 16.2 工作站规范化应明确放在哪一层

`required_workstation_id()` 会返回清理后的字符串。通过解析函数创建任务时，`InspectionTask` 能收到清理结果。

但直接调用：

```python
InspectionTask(" ST-07 ", ...)
```

`__post_init__()` 当前只调用校验函数，没有把返回的清理结果写回字段。

可以选择一种明确契约：

1. 只在解析边界规范化；领域构造器只校验。
2. 领域对象也保证规范化，在 frozen dataclass 的 `__post_init__()` 中使用 `object.__setattr__()`。

### 16.3 TaskEvent 可以增加自身校验

`transition_to()` 已经校验 `occurred_at`，因此正常业务路径安全。

如果希望直接构造 `TaskEvent(...)` 也永远合法，可以给它增加 `__post_init__()`：

- `occurred_at` 必须 aware。
- `from_status` 与 `to_status` 不能相同。
- 各字段必须是正确领域类型。

### 16.4 删除练习遗留占位

正式实现中仍保留：

```python
def exercise_not_implemented() -> T:
    raise NotImplementedError(...)
```

以及只服务于它的 `TypeVar`。功能已经完成后，可以在单独清理步骤中删除。

### 16.5 代码格式

可以在以后学习 Ruff/格式化工具的当天再统一处理：

- 运算符两侧空格。
- 函数之间保留两个空行。
- 字典和长表达式分行。
- 错误消息大小写与空格统一。

这些属于可读性改进，不应为了美化提前安装当天计划未要求的工具。

---

## 17. Java 工程师迁移速查

| Python | Java 中相近概念 | 关键差异 |
|---|---|---|
| `Enum` | `enum` | Python 成员可结合 str value |
| `isinstance(x, T)` | `x instanceof T` | Python 的 bool 是 int 子类 |
| `@dataclass` | POJO / record / Lombok | 类型标注默认不做运行时校验 |
| `frozen=True` | immutable object / record | 更新通常使用 `replace()` |
| `__post_init__()` | 构造器末尾校验 | 由 dataclass 自动调用 |
| `default_factory` | 构造时生成默认值 | 必须传函数，不能提前调用 |
| `raise ValueError` | `throw IllegalArgumentException` | Python 没有 checked exception 强制声明 |
| `raise ... from exc` | 带 cause 的异常构造器 | 明确保留异常链 |
| `Mapping` | `Map` 接口 | 迭代 Mapping 默认得到 key |
| `tuple` | record / immutable list | Python 内置、有序且不可变 |
| 模块级函数 | static utility function | Python 不需要专门创建工具类 |

---

## 18. 常见错误清单

1. 把类型标注误认为运行时校验。
2. 使用普通字符串保存状态，导致拼写错误。
3. 用 `isinstance(True, int)` 判断 retry，意外接受 bool。
4. 把 `uuid4()` 写成字段的固定默认值，而不是 `default_factory=uuid4`。
5. 给 frozen dataclass 字段直接赋值。
6. 状态转换直接修改原对象，没有创建事件。
7. 比较 naive 和 aware datetime。
8. 只检查 `tzinfo`，没有检查 `utcoffset()`。
9. deadline 与 created_at 相等时错误地判为合法。
10. 序列化时直接输出 Enum、UUID 或 datetime。
11. 在类外顶格写需要 `self` 的方法。
12. 把模块级序列化函数错误缩进到类中。
13. 用 `print(assertEqual(...))` 期待看到 True。
14. 练习文件命名为 `json.py`、`datetime.py`，遮蔽标准库。
15. PyCharm 运行配置仍指向已经失效的 `/tmp/...` 映射。
16. Windows 隐藏扩展名导致文件实际为 `.py.py`。

---

## 19. 复习时的自检问题

### 基础

1. `TaskStatus.PENDING` 和 `TaskStatus.PENDING.value` 分别是什么？
2. `@unique` 检查的“唯一”是什么？它和 UUID 有什么区别？
3. `if not isinstance(raw, str)` 在什么情况下进入 if？
4. 为什么 `True` 不能作为合法的 `retry_limit=1`？
5. `tuple[str, ...]` 中的 `...` 表示什么？

### 中等

1. 为什么 `Priority(raw)` 应放在 `try/except` 中？
2. 为什么异常消息应写 `task_id must be a UUID string`，而不是 `raw must be a string`？
3. 为什么 frozen dataclass 的状态转换使用 `replace()`？
4. `__post_init__()` 和 `parse_inspection_task()` 的职责有什么区别？
5. 为什么 `task_to_dict()` 可以顶格写，而 `transition_to()` 要写在类中？

### 较难

1. 为什么合法转换必须同时返回新任务和 TaskEvent？
2. 为什么终态即使没有单独写 `if status is COMPLETED` 也能被拒绝？
3. `2026-07-28T17:00:00+08:00` 为什么等于 `2026-07-28T09:00:00+00:00`？
4. 如果允许 `occurred_at == created_at`，拒绝条件应该使用 `<` 还是 `<=`？
5. 哪些规则属于外部 Schema，哪些规则必须放在领域模型中？

---

## 20. 一句话总结

W01-D02 最重要的成果是：

> 你已经能够把不可信的外部字典解析成满足业务规则的不可变领域对象，通过白名单安全地推进状态并生成审计事件，最后把领域对象转换为稳定、可测试、可 JSON 编码的输出契约。
