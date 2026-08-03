# W01-D01 与 W01-D02 技术英语及口语训练手册

> 适用范围：W01-D01「Python 工程基线与项目骨架」和 W01-D02「Enum、dataclass、输入校验与领域模型」  
> 项目：Industrial Robot Operations Agent  
> 目标读者：从 Java 迁移到 Python、希望能够用英语解释自己代码的工程师

---

## 1. 这份文档要解决什么问题

这份文档不是普通的单词表。它要帮助你完成三个层次的能力迁移：

1. **看懂**：看到英语术语时，知道它在当前项目中指什么。
2. **说清楚**：可以用简单、准确的英语解释某段代码的职责。
3. **接受追问**：能够回答面试官或同事关于设计选择、测试证据和当前限制的问题。

复习时不要一开始背完整三分钟稿。推荐按照以下顺序练习：

```text
术语 → 单句 → 两句连接 → 看提示词复述 → 回答追问 → 完整项目说明
```

本手册中的事实以项目实际证据为准：

- W01-D01：6 个 `unittest` 测试通过。
- W01-D02：8 个领域模型固定测试通过。
- W01-D01 + D02：14 个全量回归测试通过。
- Pydantic、pytest 和 Ruff 在当时均未完成安装或验收，因此不能说成已经验证。

---

## 2. D01 与 D02 的技术主线

| 学习日 | 技术问题 | 你的解决方案 | 英语表达重点 |
|---|---|---|---|
| W01-D01 | 怎样建立可运行、可测试的 Python 工程基线 | `src` 布局、`pyproject.toml`、`unittest`、输入清理、避免共享可变状态 | project structure、baseline、test evidence、limitation |
| W01-D02 | 怎样让不可信外部数据安全进入领域核心 | validation boundary、Enum、frozen dataclass、domain invariant、状态白名单、事件和序列化 | validation、immutability、state transition、serialization |

两天连起来后的完整数据流是：

```text
external input
    ↓
validation and normalization
    ↓
trusted domain object
    ↓
controlled state transition
    ↓
new task + immutable event
    ↓
JSON-friendly output
    ↓
unittest evidence
```

可以用一句英语概括：

> I built a testable Python project that validates external input, protects domain invariants, controls state transitions, and produces stable serialized output.

中文：

> 我建立了一个可测试的 Python 项目。它会校验外部输入、保护领域不变量、控制状态转换，并生成稳定的序列化输出。

---

## 3. W01-D01 核心术语

| 术语 | 中文理解 | 在项目中的含义 | 示例句 |
|---|---|---|---|
| package | 包 | 可以被导入的一组 Python 模块 | `industrial_task_service` is the main Python package. |
| module | 模块 | 一个 `.py` 文件 | `work_order.py` is a Python module. |
| import path | 导入路径 | Python 查找包和模块的路径 | The import path includes the `src` directory. |
| source layout | 源码布局 | 源码、测试和配置的目录组织方式 | I used a `src` layout. |
| project metadata | 项目元数据 | 项目名、版本、Python 要求等信息 | Project metadata belongs in `pyproject.toml`. |
| build backend | 构建后端 | 执行 Python 包构建的工具 | The build backend is configured in `pyproject.toml`. |
| virtual environment | 虚拟环境 | 隔离项目依赖的 Python 环境 | A virtual environment isolates project dependencies. |
| dependency | 依赖 | 项目运行或开发需要的外部库 | `unittest` is in the standard library, not a third-party dependency. |
| test discovery | 测试发现 | 测试框架自动寻找测试文件和测试方法 | `unittest discover` found all test modules. |
| traceback | 异常堆栈 | 从错误发生位置向上展示调用路径的信息 | I read the final line of the traceback first. |
| baseline | 基线 | 后续改动可以比较和回归验证的起点 | D01 established the project baseline. |
| reproducible | 可复现的 | 在相同条件下能得到相同结果 | The command gives a reproducible test result. |
| mutable default | 可变默认值 | 可能在多次函数调用间共享的列表或字典默认参数 | A mutable default can cause shared state between calls. |
| normalization | 规范化 | 去除空格、统一大小写等数据清理 | The function normalizes station IDs. |
| regression test | 回归测试 | 确认新改动没有破坏旧功能的测试 | I ran the full regression test suite. |

### 3.1 D01 最重要的六个句型

1. **I started with ...**

   > I started with a small Python package under the `src` directory.

2. **The problem was ...**

   > The problem was a PyCharm and WSL temporary-path error.

3. **I decided to ...**

   > I decided to run `unittest` as a normal Python module.

4. **The evidence was ...**

   > The evidence was that all six tests passed with exit code zero.

5. **The main gap was ...**

   > The main gap was my limited experience with Python project structure and testing.

6. **The current limitation is ...**

   > The current limitation is that pytest, Ruff, and coverage were not verified.

### 3.2 D01 的问题—决策—证据—限制结构

工程师介绍工作时，不要只说 “I wrote some code”。使用下面的结构：

```text
Problem → Decision → Evidence → Limitation
```

完整示例：

> The problem was that PyCharm tried to run a test from a nonexistent temporary WSL path. I decided to use a normal Python module configuration and run `python3 -m unittest`. The evidence was that all six tests passed with exit code zero. The limitation is that pytest, Ruff, and coverage were not verified.

这个结构的价值是：它同时说明了你遇到了什么、如何判断、结果是否可靠，以及你没有夸大什么。

---

## 4. W01-D02 核心术语

| 术语 | 中文理解 | 在项目中的含义 | 示例句 |
|---|---|---|---|
| external payload | 外部载荷/外部输入数据 | 来自 API、消息或文件、尚未被信任的数据 | The function receives an external payload. |
| validation boundary | 校验边界 | 外部数据进入领域模型前集中校验的位置 | `parse_inspection_task` acts as the validation boundary. |
| enumeration / Enum | 枚举 | 一组有限且有名称的合法值 | `TaskStatus` is an enumeration. |
| immutable object | 不可变对象 | 创建后不能直接改字段的对象 | `InspectionTask` is an immutable object. |
| domain invariant | 领域不变量 | 对有效领域对象始终成立的业务规则 | `deadline > created_at` is a domain invariant. |
| whitelisted transition | 白名单状态转换 | 只有明确列出的状态变化才合法 | Moving from PENDING to APPROVED is a whitelisted transition. |
| terminal state | 终态 | 不能再转换到其他状态的状态 | COMPLETED is a terminal state. |
| timezone-aware | 带时区信息的 | `datetime` 含可用时区偏移 | Both timestamps must be timezone-aware. |
| identifier | 标识符 | 唯一标识任务的 UUID | The task ID is a UUID identifier. |
| immutable event | 不可变事件 | 对一次状态变化的只读记录 | Each transition creates an immutable event. |
| serialization | 序列化 | 把领域对象转换成适合传输或存储的数据 | The function prepares the task for serialization. |
| JSON-friendly | 适合 JSON 的 | 只包含 JSON 能处理的基础类型 | The serializer returns a JSON-friendly dictionary. |
| input schema | 输入 Schema | 外部字段的形状、类型和基础格式定义 | The input schema reports field-level errors. |
| error reporting | 错误报告 | 向调用方清晰说明哪个字段不合法 | Pydantic can provide structured error reporting. |

### 4.1 D02 最重要的六个句型

1. **外部输入与边界**

   > The external payload is parsed and validated at the system boundary.

2. **为什么需要校验**

   > The payload is untrusted and must satisfy our rules before entering the domain model.

3. **不可变对象与不变量**

   > The frozen domain object enforces deterministic invariants.

4. **状态转换**

   > Only whitelisted state transitions are allowed.

5. **新对象与事件**

   > Every valid transition returns a new task and an immutable event without modifying the original task.

6. **序列化**

   > The serialization functions transform domain objects into JSON-friendly dictionaries.

---

## 5. 关键技术内容应该怎样用英语解释

### 5.1 `src` layout

简短回答：

> I use a `src` layout to separate application code from tests and project configuration.

进一步解释：

> It also helps prevent accidental imports from the project root and makes the test environment closer to an installed package.

Java 对照理解：

> It plays a role similar to separating `src/main` from `src/test` in a Java project, although Python import behavior is different.

### 5.2 `pyproject.toml`

正确表达：

> `pyproject.toml` contains project metadata and tool configuration. Application logic belongs in Python source files, not in `pyproject.toml`.

不要说：

> Application code goes to `pyproject.toml`.

应该说：

> Application code goes **in source files**.

这里 `in` 表示内容位于文件内部；`to` 更像移动的方向。

### 5.3 type hints 与运行时校验

> Python type hints describe expected types, but they do not automatically validate runtime input.

如果被追问：

> Runtime validation still requires explicit checks or a validation library such as Pydantic.

注意：这里是在解释能力边界，不代表 Pydantic 已经在 D02 环境中验收。

### 5.4 mutable default

> A mutable default argument can be shared between function calls, so one call may unexpectedly affect another call.

你的处理方式：

> I used `None` as the default and created a new list inside the function. I also copied caller-provided data instead of mutating it.

### 5.5 为什么 `bool` 不能当整数

> In Python, `bool` is a subclass of `int`, so `isinstance(True, int)` returns `True`. However, the domain rule requires a real integer value, so the code explicitly rejects booleans.

这句话体现了两层：

- Python 的类型事实：`bool` 是 `int` 的子类。
- 项目的领域规则：布尔值在这里不能被当作优先级或重试次数。

### 5.6 validation boundary

> In my code, the `parse_inspection_task` function acts as the validation boundary because it receives the external mapping, validates and normalizes its fields, and creates a trusted `InspectionTask`.

这里不应说 `domain.py acts as the boundary`，因为 `domain.py` 是整个模块；真正承担边界职责的是具体函数。

### 5.7 domain invariant

> A domain invariant is a rule that must always be true for every valid domain object.

本项目示例：

> One important domain invariant is that the deadline must be later than the creation time.

另一个示例：

> The retry limit must be an integer from zero to three, and a boolean is not accepted.

### 5.8 immutable object

> `InspectionTask` is immutable because its dataclass is declared with `frozen=True`.

为什么这样设计：

> Immutability prevents callers from bypassing the state machine by changing the status field directly.

### 5.9 state transition 与 `ALLOWED`

准确表达：

> `TaskStatus` defines the available states, while the `ALLOWED` mapping defines which transitions are permitted.

这两个概念不能混在一起：

- `TaskStatus`：有哪些状态。
- `ALLOWED`：这些状态之间允许怎样移动。

项目中的白名单：

```text
PENDING  → APPROVED or CANCELLED
APPROVED → RUNNING or CANCELLED
RUNNING  → COMPLETED, FAILED, or CANCELLED
```

终态：

```text
COMPLETED, FAILED, CANCELLED
```

英文：

> COMPLETED, FAILED, and CANCELLED are terminal states because they cannot transition to another state.

### 5.10 为什么返回新任务和事件

> A valid transition returns a new task with the target status and a `TaskEvent` that records what happened.

事件记录：

- 哪个任务发生了变化；
- 原状态是什么；
- 新状态是什么；
- 变化发生在什么时间。

进一步解释：

> The original task remains unchanged. This makes state changes explicit, predictable, and easier to audit.

### 5.11 timezone-aware datetime

> A timezone-aware datetime contains enough timezone information to identify an exact point in time.

本项目规则：

> Both `created_at` and `deadline` must be timezone-aware, and `deadline` must be later than `created_at`.

为什么输出时转 UTC：

> The serializer converts timestamps to UTC so that different systems can compare and store them consistently.

### 5.12 serialization

> The `task_to_dict` function prepares an `InspectionTask` for serialization by transforming it into a JSON-friendly dictionary.

转换规则：

- Enum 使用 `.value`；
- UUID 转换为字符串；
- 时间转换为 UTC ISO-8601 字符串；
- 只输出契约规定的字段。

### 5.13 Pydantic Schema 与领域模型

最重要的职责边界：

| 层 | 主要职责 |
|---|---|
| Pydantic input schema | 外部字段形状、类型、基础格式和结构化错误报告 |
| domain model | 领域不变量、状态机、不可变更新和领域事件 |

推荐英语回答：

> A Pydantic schema can validate the shape, types, and basic formats of external fields and provide structured error messages. The domain model protects business invariants and state transitions. They should work together, but we should not put every business rule into the interface schema or allow raw dictionaries to enter the domain core directly.

当被问到 “Where is the Pydantic idea reflected?” 时，可以回答：

> The idea is reflected in treating external input as a separate model with explicit field definitions and validation before domain-object creation. However, Pydantic itself was not verified in the D02 environment.

---

## 6. 常见英语错误与修正

### 6.1 语法和用词

| 容易说错 | 推荐表达 | 原因 |
|---|---|---|
| robotics agent systems | robotic agent systems | `robotic` 是形容词 |
| industry robot operations | industrial robot operations | `industrial` 修饰机器人作业 |
| It is very pleasure. | It is a pleasure. | 固定表达 |
| It also help ... | It also helps ... | 第三人称单数 |
| cause it receives ... | because it receives ... | 正式说明使用 `because` |
| receives and created | receives and creates | 并列谓语时态一致 |
| an immutable object because the dataclass is frozen（句点拆开） | It is immutable because the dataclass is frozen. | 避免 sentence fragment |
| payload ... they | payload ... it | 单复数一致 |
| which is defines | which defines / which is defined | 主动与被动不能混合 |
| schemas validation | schema validation | `schema` 作定语 |
| prepare ... for serializaion | prepare ... for serialization | 拼写 |
| function function | function | 删除重复 |
| by transform | by transforming | `by` 后接动名词 |
| to review and improving | to review and improve | 并列结构一致 |
| temperature path | temporary path | temporary 表示临时的 |
| access code zero | exit code zero | 测试进程使用 exit code |

### 6.2 单复数

D02 口语中尤其要注意词尾 `/s/` 或 `/z/`：

- object → objects
- transition → transitions
- field → fields
- test → tests
- rule → rules
- state → states

练习：

```text
one object → two objects
one transition → allowed transitions
one field → required fields
one test → eight tests
one state → terminal states
```

### 6.3 重要拼写

```text
function
serialization
immutable
validation
transition
enumeration
identifier
deterministic
reproducible
timezone-aware
```

---

## 7. 30 秒自我介绍：从看稿到脱稿

不要直接要求自己一次脱稿。分四步完成。

### 7.1 逐短语跟读

```text
My name is Heisenberg.
I have experience in Java development.
I am now moving into industrial AI
and robotic agent systems.
I am building an industrial robot operations agent
with Python on WSL.
My current focus is
project structure,
input validation,
and reliable domain models.
```

### 7.2 两句连接

每次只连两句：

> My name is Heisenberg, and I have experience in Java development.

> I am now moving into industrial AI and robotic agent systems.

> I am building an industrial robot operations agent with Python on WSL.

> My current focus is project structure, input validation, and reliable domain models.

### 7.3 看提示词复述

只看下面的提示词，不看完整句：

```text
name
Java
industrial AI
robotic agent systems
Python on WSL
structure / validation / domain model
```

### 7.4 完整参考版本

> My name is Heisenberg, and I have experience in Java development. I am now moving into industrial AI and robotic agent systems. I am building an industrial robot operations agent with Python on WSL. My current focus is Python project structure, input validation, and reliable domain models.

---

## 8. W01-D01 口语练习

### 8.1 一分钟项目说明

> In W01-D01, I established a Python engineering baseline for an industrial robot operations agent. I used a `src` layout to separate application code from tests and project configuration. I implemented work-order validation and normalization, and I avoided mutating caller-provided data. I also learned why mutable default arguments can cause shared state and why booleans need explicit rejection when a real integer is required. I used Python's standard-library `unittest` framework. Six tests passed with exit code zero. Pytest, Ruff, and coverage were not verified.

### 8.2 D01 面试问题

#### Q1. Why did you use a `src` layout?

> I used a `src` layout to separate application code from tests and configuration. It also helps prevent accidental imports from the project root and makes testing closer to installed-package behavior.

#### Q2. Do Python type hints validate runtime input?

> No. Type hints describe expected types, but they do not automatically reject invalid runtime values. Explicit checks or a validation library are still required.

#### Q3. Why did you reject `True` as an integer priority?

> Python treats `bool` as a subclass of `int`, but the domain rule requires a real integer priority. Therefore, the code explicitly rejects booleans.

#### Q4. Why did you avoid a list as a default argument?

> A mutable default list may be shared between calls. I used `None` and created a new list inside the function so that different calls do not share state.

#### Q5. How did you diagnose the PyCharm problem?

> I read the final exception line and found that PyCharm was trying to use a nonexistent temporary WSL path. I changed the run strategy to a normal Python module command and reran the complete test suite.

#### Q6. What did the D01 evidence prove?

> It proved that the required work-order and attempt behavior passed six standard-library tests. It did not prove pytest, Ruff, coverage, API, database, or robot integration.

---

## 9. W01-D02 口语练习

### 9.1 一分钟项目说明

> In W01-D02, I implemented a validated inspection-task domain model. The `parse_inspection_task` function acts as the validation boundary for untrusted external payloads. It validates UUIDs, enumerations, retry limits, and timezone-aware timestamps before creating an immutable `InspectionTask`. A key domain invariant requires the deadline to be later than the creation time. The `ALLOWED` mapping defines whitelisted state transitions, and terminal states cannot restart. Every valid transition returns a new task and an immutable event. Eight D02 tests and fourteen full regression tests passed.

### 9.2 D02 面试问题

#### Q1. Which function acts as the validation boundary?

> The `parse_inspection_task` function acts as the validation boundary because it receives the external mapping, validates its fields, and creates a trusted `InspectionTask`.

#### Q2. Why validate the payload before creating a domain object?

> External data is untrusted. It must satisfy the project's input rules before it enters the domain core.

#### Q3. What is a domain invariant?

> A domain invariant is a rule that must remain true for every valid domain object. In this project, the deadline must be later than the creation time.

#### Q4. Why is `InspectionTask` immutable?

> It is immutable because the dataclass is frozen. This prevents callers from changing the status directly and bypassing the state machine.

#### Q5. What is the difference between `TaskStatus` and `ALLOWED`?

> `TaskStatus` defines the available states. The `ALLOWED` mapping defines which transitions between those states are permitted.

#### Q6. Why return a new object during a transition?

> Returning a new object keeps the original task unchanged and makes every state change explicit and predictable.

#### Q7. Why create a `TaskEvent`?

> The event records the task ID, the previous status, the new status, and the time of the transition. It provides an auditable record of what happened.

#### Q8. Why must timestamps be timezone-aware?

> A timezone-aware timestamp identifies an exact point in time. Without timezone information, timestamps from different systems can be ambiguous.

#### Q9. Why convert timestamps to UTC during serialization?

> UTC provides a consistent representation across systems and time zones.

#### Q10. What is the role of serialization?

> Serialization converts domain-specific values such as UUIDs, enums, and datetimes into JSON-friendly values for storage or transmission.

#### Q11. What should Pydantic validate?

> Pydantic should validate external field shapes, types, and basic formats and provide clear error messages.

#### Q12. What should remain in the domain model?

> Business invariants, state transitions, immutable updates, and domain events should remain in the domain model.

#### Q13. What did the D02 evidence prove?

> Eight fixed D02 tests passed, and the fourteen-test regression suite also passed. This proves the tested in-memory domain behavior, but not Pydantic, API, database, robot, or safety behavior.

---

## 10. D01 + D02 综合三分钟说明

先分段练习，最后再连接。

### 第一段：背景与工程基线

> I have experience in Java development, and I am moving into industrial AI and robotic agent systems. In W01-D01, I established a Python engineering baseline for an industrial robot operations agent. I used a `src` layout to separate application code from tests and project configuration. I also used `pyproject.toml` for project metadata and tool configuration.

### 第二段：D01 输入处理与 Python 差异

> I implemented work-order validation and normalization. The code rejects missing fields, blank station IDs, unsupported status values, duplicate IDs, and invalid priorities. It does not mutate caller-provided input. I also handled two Python-specific issues: mutable default arguments can share state between calls, and booleans are subclasses of integers even when the domain must reject them.

### 第三段：D02 领域模型

> In W01-D02, I added a validated inspection-task domain model. The `parse_inspection_task` function acts as a validation boundary for untrusted external payloads. It validates UUIDs, enum values, retry limits, and timezone-aware timestamps before constructing an immutable `InspectionTask`. One key domain invariant is that the deadline must be later than the creation time.

### 第四段：状态机、事件与序列化

> `TaskStatus` defines the available states, while the `ALLOWED` mapping defines whitelisted transitions. Terminal states cannot restart. Each valid transition returns a new task and an immutable event without modifying the original task. The serialization functions convert enum values, UUIDs, and timestamps into stable JSON-friendly dictionaries.

### 第五段：证据与限制

> I verified D01 with six standard-library tests. I verified D02 with eight fixed tests, and the complete fourteen-test regression suite passed. These results provide evidence for the tested Python domain behavior. However, Pydantic, pytest, Ruff, API integration, database persistence, and physical robot behavior were not verified, so I do not claim them as completed.

### 综合完整稿

> I have experience in Java development, and I am moving into industrial AI and robotic agent systems. In W01-D01, I established a Python engineering baseline for an industrial robot operations agent. I used a `src` layout to separate application code from tests and project configuration, and I used `pyproject.toml` for metadata and tool configuration. I implemented work-order validation and normalization without mutating caller-provided input. I also handled Python-specific issues such as mutable default arguments and the fact that booleans are subclasses of integers.  
>
> In W01-D02, I added a validated inspection-task domain model. The `parse_inspection_task` function acts as a validation boundary for untrusted external payloads. It validates UUIDs, enum values, retry limits, and timezone-aware timestamps before constructing an immutable `InspectionTask`. A key domain invariant requires the deadline to be later than the creation time. `TaskStatus` defines the available states, while the `ALLOWED` mapping defines whitelisted transitions. Terminal states cannot restart. Each valid transition returns a new task and an immutable event without modifying the original task. The serialization functions produce stable JSON-friendly dictionaries.  
>
> I verified D01 with six standard-library tests. D02 had eight fixed tests, and the complete fourteen-test regression suite passed. These results prove the tested Python domain behavior. Pydantic, pytest, Ruff, API integration, database persistence, and physical robot behavior were not verified, so I do not claim them as completed.

---

## 11. 分阶段口语训练计划

### Stage 1：短语跟读

目标：先把技术词说清楚，不要求完整句。

每天读三轮：

```text
source layout
project metadata
test discovery
mutable default
external payload
validation boundary
domain invariant
immutable object
whitelisted transition
terminal state
timezone-aware timestamp
JSON-friendly dictionary
```

第一轮慢速，第二轮正常速度，第三轮加入上下文短语。

### Stage 2：单句表达

每次只说一句：

1. I use a `src` layout.
2. Type hints do not validate runtime input.
3. The external payload is untrusted.
4. The parser acts as a validation boundary.
5. The task is immutable.
6. The deadline rule is a domain invariant.
7. Only whitelisted transitions are allowed.
8. The serializer returns a JSON-friendly dictionary.

### Stage 3：两句连接

使用连接词 `because`、`so`、`while`、`but`：

> The payload is untrusted, so it must be validated before entering the domain model.

> `TaskStatus` defines the available states, while `ALLOWED` defines valid transitions.

> The task is immutable because the dataclass is frozen.

> Type hints describe expected types, but they do not validate runtime values.

### Stage 4：提示词复述

D01 提示卡：

```text
src layout
work-order validation
mutable default
bool versus int
six tests
pytest/Ruff not verified
```

D02 提示卡：

```text
external payload
validation boundary
immutable task
deadline invariant
ALLOWED mapping
new task + event
serialization
8 / 14 tests
limitations
```

要求：只看提示词，说 60～90 秒。

### Stage 5：技术追问

让口语教练一次只问一个问题。回答结构：

```text
Direct answer
→ Why
→ Example from my code
→ Evidence or limitation
```

例如：

> The parser acts as the validation boundary. This is necessary because external input is untrusted. In my code, it validates the UUID, priority, retry limit, and timestamps before creating an `InspectionTask`. The related D02 tests passed.

### Stage 6：完整说明

先分别完成 D01 一分钟和 D02 一分钟，再尝试两到三分钟综合说明。

如果卡住：

1. 允许看提示词；
2. 一次只说一段；
3. 教练只改一个最重要错误；
4. 重说修正后的句子；
5. 最后才尝试完整脱稿。

---

## 12. 口语教练反馈格式

每次完成一个答案后，使用下面的反馈卡：

```text
Feedback Card
- Overall score: __/100
- Fluency and naturalness: __/10
- Technical clarity: __/10
- Grammar accuracy: __/10
- Most important correction:
- Improved sentence:
- Delivery note:
- Pronunciation not fully verified: yes/no
```

评分标准：

| 维度 | 重点 |
|---|---|
| Technical accuracy | 是否正确区分 type hint、validation、domain invariant、Enum、ALLOWED 和 serialization |
| Evidence discipline | 是否只声称真实通过的 6、8、14 个测试 |
| Fluency | 是否能用短句稳定表达，而不是追求复杂长句 |
| Grammar | 主谓一致、单复数、时态和连接词是否正确 |
| Pronunciation | 技术术语和词尾是否清晰；仅凭文字转录不能完全确认 |

---

## 13. 可直接用于实时语音会话的 Prompt

```text
You are my technical English speaking coach for W01-D01 and W01-D02 of my
Industrial Robot Operations Agent learning project.

My background:
- I am a Java developer moving into Python, industrial AI, and robotic agent systems.
- I use Windows 11 with WSL2 Ubuntu 24.04.
- D01 covered Python project structure, src layout, pyproject.toml, unittest,
  input normalization, mutable defaults, bool versus int, and traceback diagnosis.
- D01 evidence: six standard-library tests passed.
- D02 covered external payload validation, Enum, frozen dataclass, UUID,
  timezone-aware datetime, domain invariants, whitelisted state transitions,
  immutable events, serialization, and the boundary between Pydantic schemas
  and domain models.
- D02 evidence: eight fixed tests passed and fourteen full regression tests passed.
- Pydantic, pytest, Ruff, API, database, and robot integration were not verified.

Training rules:
1. Do not begin by demanding an off-script 30-second introduction.
2. Start with phrase-by-phrase repetition, then pair two sentences, then let me
   retell from cue words, and only then ask for a complete introduction.
3. Ask only one question at a time and wait until I say “Finished.”
4. After each completed answer, give this Feedback Card:
   - Overall score: __/100
   - Fluency and naturalness: __/10
   - Technical clarity: __/10
   - Grammar accuracy: __/10
   - Most important correction:
   - Improved sentence:
   - Delivery note:
5. Correct only the most important error first, and ask me to repeat the improved
   sentence once.
6. If I get stuck, break the sentence into short phrases instead of showing a long
   replacement answer immediately.
7. Pay special attention to:
   robotic, industrial, temporary path, exit code, expected types, objects,
   transitions, fields, tests, validation, immutable, serialization, and timezone-aware.
8. Do not claim pronunciation was verified if you only have a transcript.

Training stages:
Stage 1: guided self-introduction.
Stage 2: D01 questions about project structure, type hints, mutable defaults,
bool versus int, unittest, traceback, evidence, and limitations.
Stage 3: D02 questions about validation boundary, domain invariants, immutability,
TaskStatus versus ALLOWED, terminal states, TaskEvent, aware datetime, and serialization.
Stage 4: Pydantic schema versus domain-model responsibilities.
Stage 5: problem-decision-evidence-limitation answers.
Stage 6: four short project-summary sections, followed by an optional full
two-to-three-minute summary.
Stage 7: targeted pronunciation review and a final score report.

Begin with the first phrase of the guided self-introduction:
“My name is Heisenberg.”
```

---

## 14. 英语学习日志

### 14.1 D01 参考日志

> I established a Python engineering baseline for an industrial robot operations agent. I used a `src` layout to separate application code from tests and configuration. I implemented work-order validation and normalization without mutating caller-provided input. I also learned that mutable default arguments can cause shared state and that Python booleans are subclasses of integers. A PyCharm and WSL temporary-path error prevented the original test runner from working, so I used a normal `unittest` module command. All six tests passed with exit code zero. Pytest, Ruff, and coverage were not verified.

### 14.2 D02 已完成日志

> I implemented W01-D02. The `parse_inspection_task` function acts as a validation boundary for untrusted external payloads. It checks required fields and creates an immutable `InspectionTask`. A key domain invariant requires `deadline` to be later than `created_at`. The `ALLOWED` mapping uses `TaskStatus` members to define whitelisted transitions, and terminal states cannot restart. Each valid transition returns a new task and an immutable event. The serialization functions produce JSON-friendly dictionaries. A Pydantic schema validates external fields' shapes, types, and basic formats and reports errors. The external input model and internal domain model should work together, but we should neither put every business rule into the interface schema nor allow raw dictionaries to enter the domain core directly. Eight tests provide evidence.

---

## 15. 七天复习安排

### Day 1：术语

- 读 D01 和 D02 术语表。
- 每个术语说一个简单句。
- 不背长稿。

### Day 2：D01

- 完成 30 秒自我介绍。
- 回答 6 个 D01 问题。
- 重点练习 `src layout`、`mutable default`、`exit code`。

### Day 3：D02

- 回答 13 个 D02 问题。
- 重点区分 `TaskStatus` 和 `ALLOWED`。
- 重点练习复数词尾。

### Day 4：Schema 与领域模型

- 用 60 秒说明两者职责。
- 回答“为什么不能把所有规则放进 Schema”。
- 明确说出 Pydantic 未验收。

### Day 5：证据表达

- 使用 Problem—Decision—Evidence—Limitation 结构。
- 准确说出 6、8、14 三个数字分别代表什么。
- 练习不夸大结论。

### Day 6：综合说明

- 看提示词完成两分钟说明。
- 每段结束后暂停，不追求一次说完。
- 记录三个最常见错误。

### Day 7：模拟面试

- 完成 30 秒介绍。
- 随机回答 8 个技术问题。
- 完成两到三分钟项目总结。
- 使用反馈卡评分并记录下一轮重点。

---

## 16. 最终自检清单

如果下面的问题大部分可以不用看答案完成，说明 D01+D02 技术英语已经形成初步输出能力。

### D01

- [ ] 我能解释为什么使用 `src` layout。
- [ ] 我能解释 `pyproject.toml` 的职责。
- [ ] 我能说明 type hints 不等于运行时校验。
- [ ] 我能解释 mutable default 的风险。
- [ ] 我能解释为什么显式拒绝 bool。
- [ ] 我能用 Problem—Decision—Evidence—Limitation 说明 PyCharm/WSL 问题。
- [ ] 我能准确说出 D01 有 6 个测试通过。

### D02

- [ ] 我能解释什么是 external payload。
- [ ] 我能指出 `parse_inspection_task` 是 validation boundary。
- [ ] 我能给出一个 domain invariant。
- [ ] 我能解释为什么 `InspectionTask` 不可变。
- [ ] 我能区分 `TaskStatus` 与 `ALLOWED`。
- [ ] 我能说出三种 terminal states。
- [ ] 我能解释为什么转换返回 new task + event。
- [ ] 我能解释 timezone-aware datetime 和 UTC。
- [ ] 我能解释 serialization 的字段转换。
- [ ] 我能区分 Pydantic Schema 与领域模型的职责。
- [ ] 我能准确说出 D02 为 8 个测试、全量回归为 14 个测试。

### 口语

- [ ] 我能完成 30 秒自我介绍。
- [ ] 我能看提示词完成 D01 一分钟说明。
- [ ] 我能看提示词完成 D02 一分钟说明。
- [ ] 我能回答追问，而不是只背稿。
- [ ] 我会主动说明未验收项。
- [ ] 我能清楚读出 objects、transitions、fields、tests 的复数词尾。

---

## 17. 一句话记忆

> D01 taught me how to build and verify a Python project baseline; D02 taught me how to turn untrusted external input into a validated, immutable, and auditable domain model.

中文：

> D01 教会我如何建立并验证 Python 工程基线；D02 教会我如何把不可信外部输入变成经过校验、不可变且可审计的领域模型。
