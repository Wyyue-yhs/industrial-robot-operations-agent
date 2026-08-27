# W07_D07 导师逐单元指导版（Java 工程背景 · 大白话 + 实测对账）

> **配套文档**：W07_D07_周复盘与休息、三向迁移版详细教程、双轨英语任务卡、W07参考工程与终审报告  
> **指导方式**：证据先行；风险倒推；简单→中等→困难；逐行解释；故障教学；Java迁移  
> **学员画像**：熟悉Java工程，需要迁移到Python、工业协议、ROS 2与IT/OT边界  
> **硬性规则**：周日只审计60～90分钟；不安装、不连接生产OT、不把Fallback冒充真实协议；每单元代码逐行全覆盖  
> **今日主题**：W07本地参考合同门、历史Phase3 Gate A、Phase3 Gate B、唯一W08入口与休息

## 0. 本机实测情况说明（诚实声明，先看这里）

### 0.1 证据主体与环境

```text
主体：指导者对共享W07参考副本的环境对账
环境：Ubuntu 24.04 WSL
Python：3.12.3
时间：2026-08-10T22:04:48+08:00
工作目录：w07_inputs/W07_参考代码_静态与Fallback已验证
```

该结果只证明参考实现能在记录环境中运行，不证明学员能够在关闭AI的条件下独立重建。

### 0.2 本轮真实命令与结果

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_static.py
PYTHONPYCACHEPREFIX=/tmp/w07_codex_pycache python3 -m compileall -q industrial_gateway tests scripts
command -v mosquitto mosquitto_pub psql ros2
ros2 node list
ros2 topic list -t
```

- fresh单元测试：Ran 44 tests in 0.030s，failure=0、error=0、skip=0、exit 0，记M。
- 静态检查：python_files=14、agent_industrial_write_paths=0、static_issues=0、exit 0，记S。
- compileall：exit 0，记S；它只证明当前Python文件可编译。
- mosquitto、mosquitto_pub、psql、ros2命令存在；这里只证明工具入口可用，不构成R-PROTO或R-ROS。
- 当前graph只有与W07无关的/industrial/fake_robot与/rosbag2_recorder，Topic只有/parameter_events与/rosout；无Equipment Gateway状态Topic，W07 R-ROS=P。
- 未发现opcua-client、modpoll或mbpoll，也没有启动W07 Broker、OPC UA Server或Modbus Simulator；PostgreSQL 16.14的本地socket可接受连接，但无应用用户/库/表、写入、查询或rollback raw，R-PROTO与应用数据库事务仍P。
- 旧终审报告记录41项；当前共享快照fresh为44项。历史记录保留，当前结论以fresh raw为准。
- 英语视频本地播放、字幕、3～5分钟口述和100～140词日志均未执行，保持P/N。

### 0.3 冻结调用链与权限边界

```text
localhost协议模拟器（MQTT / OPC UA Read / Modbus Read）
→ Equipment Gateway：normalize → idempotency → freshness → quality → audit
→ Repository Port / ROS EquipmentStatus投影
→ Agent：只读状态、提出巡检候选
→ Robot Adapter：仍受W06 workstation_id与Nav2边界约束

Agent工业write能力=0
Agent/VLM直接/cmd_vel能力=0
清除interlock、复位E-stop、恢复生产能力=0
```

以上是课程冻结的目标权限合同，不是本轮部署扫描结论。当前动态M只覆盖Policy枚举中的写动作拒绝，静态S只覆盖手写`AGENT_INDUSTRIAL_WRITE_PATHS=0`和有限方法别名；未知别名、网络代理、Launch/容器配置与真实部署仍为P。

### 0.4 实测汇总

| 实验 | 对应单元 | 是否实测 | 结果与限制 |
|---|---:|---:|---|
| W07标准库Fallback | 2～9 | M | 44/44；不经过真实协议网络 |
| Python静态检查 | 2、3、5、8 | S | 14文件、issues=0、Agent工业write暴露面=0 |
| Python compileall | 8 | S | exit 0；不证明业务或网络运行 |
| MQTT工具存在 | 4、9 | 已探测 | mosquitto/pub存在；未启动固定Topic闭环，R-PROTO=P |
| OPC UA工具与运行 | 5、9 | P | 无客户端、Server或subscription raw |
| Modbus工具与运行 | 6、9 | P | 无客户端、Simulator或TCP raw |
| ROS 2 W07状态链 | 7、9 | P | ros2存在；当前graph无W07状态Topic |
| PostgreSQL | 7、9 | 可选P | psql 16.14、pg_isready接受；无应用schema/write/read/rollback raw，不阻塞W07本地参考合同门 |
| 学习者80分钟纪律与英语 | 1、10 | P/N | 无学习者起止、录音、字幕和日志raw |

> 总结：W07本地参考合同门通过；历史Phase3 Gate A=109仅保留旧记录、未fresh重建；Phase3 Gate B缺W05/W06/W07运行raw，状态只能是partial/P。

---
# 知识单元 1：60～90分钟证据审计与停止条件——“周日像关账，不是临时再开一家工厂”

## 1.0 运行验证（本机实测输出）

**实际发生了什么：** 指导者在共享参考副本上完成44项测试、静态检查和compileall；没有证据证明学习者已启动自己的80分钟计时器。

**证明了什么：** 参考材料可在当前环境对账，且今天有足够证据做只读复盘。

**没有证明什么：** 不证明学习者遵守60～90分钟、不安装软件或能够独立完成复盘，因此时间纪律仍为P。

## 1.1 开篇点题

**本单元教什么：** 先冻结80分钟预算、允许动作和停止条件，再打开任何证据。

**递进：** 冻结现场 → 只读对账 → 写唯一P0 → 到点停止。

**一句总结：** 停止条件也是工程合同；没有它，复盘会退化成无上限返工。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>80分钟周复盘：到点停止</title>
<desc>现场冻结、证据对账、唯一P0、保存休息按顺序执行</desc>
<defs><marker id="w07d07u1a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">80分钟周复盘：到点停止</text>
<rect x="40" y="44" width="132" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="106" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">0～10</text>
<text x="106" y="86" text-anchor="middle" font-size="11" fill="#185FA5">冻结Git/日志</text>
<text x="106" y="104" text-anchor="middle" font-size="11" fill="#185FA5">不改代码</text>
<line x1="174" y1="82" x2="192" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07d07u1a)"/>
<rect x="196" y="44" width="132" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="262" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">10～50</text>
<text x="262" y="86" text-anchor="middle" font-size="11" fill="#3B6D11">核对M/S/P</text>
<text x="262" y="104" text-anchor="middle" font-size="11" fill="#3B6D11">保存raw</text>
<line x1="330" y1="82" x2="348" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07d07u1a)"/>
<rect x="352" y="44" width="132" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="418" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">50～70</text>
<text x="418" y="86" text-anchor="middle" font-size="11" fill="#BA7517">写唯一P0</text>
<text x="418" y="104" text-anchor="middle" font-size="11" fill="#BA7517">不并行开工</text>
<line x1="486" y1="82" x2="504" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07d07u1a)"/>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">70～80</text>
<text x="574" y="86" text-anchor="middle" font-size="11" fill="#534AB7">保存并停止</text>
<text x="574" y="104" text-anchor="middle" font-size="11" fill="#534AB7">其余时间休息</text>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">❌ 周日顺手安装Broker、OPC UA和Modbus会破坏基线</text>
<text x="60" y="190" font-size="11" fill="#7A5A1E">任一步失败都停止；不得越过失败节点继续制造下游副作用</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">Java对照：ReviewBudget是不可变值对象，不是后台加班许可</text>
<text x="60" y="270" font-size="11" fill="#534AB7">D07-U1：箭头只表达这里真实存在的执行顺序</text>
</svg>

> 这张图想钉住：停止条件也是工程合同；没有它，复盘会退化成无上限返工。

## 1.2 逐行拆解

#### 本单元代码锚点

```python
from dataclasses import dataclass
@dataclass(frozen=True)
class ReviewBudget:
    minutes: int = 80
    def __post_init__(self) -> None:
        if not 60 <= self.minutes <= 90:
            raise ValueError('review must be 60..90 minutes')
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `from dataclasses import dataclass` | 使用标准值对象表达预算，便于测试而不依赖UI计时器。 | 改成全局变量会让边界被任意覆盖。 |
| 2 | `@dataclass(frozen=True)` | 冻结实例，创建后不能把80改成180。 | 可变预算会让停止条件失去约束力。 |
| 3 | `class ReviewBudget:` | 给预算一个领域名称，而不是裸整数。 | 裸整数无法说明分钟的业务含义。 |
| 4 | `    minutes: int = 80` | 默认80分钟，落在正式计划的60～90范围内。 | 默认0会制造立即失败，默认全天会鼓励加班。 |
| 5 | `    def __post_init__(self) -> None:` | 构造完成前校验，非法对象无法流入复盘流程。 | 晚校验会先留下半有效状态。 |
| 6 | `        if not 60 <= self.minutes <= 90:` | 同时冻结上下界，避免只检查最大值漏掉敷衍复盘。 | 交换为or会让所有整数都通过。 |
| 7 | `            raise ValueError('review must be 60..90 minutes')` | 稳定异常使测试能观察违反停止条件。 | 静默修正会掩盖原始错误。 |

### 简单案例

设置80分钟，只查看Git、测试raw和证据矩阵。

> **这一段想教会我什么**：把复盘当成有入口和出口的工程任务。

### 中等案例

发现Mosquitto二进制存在，只登记工具事实，不启动新链路。

> **这一段想教会我什么**：范围控制比追求更多绿色标签更重要。

### 困难案例

发现一个安全红灯，记录最小反例和owner，仍不在周日扩展为跨协议修复。

> **这一段想教会我什么**：重大风险需要诚实升级，但不等于无边界返工。

## 1.3 知识点总结

- 先冻结预算再审计
- 证据查看与代码修改分离
- 只保留一个P0
- 90分钟无条件停止
- 时间纪律无学习者raw前保持P

## 1.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 不可变预算 | `frozen dataclass` | `record ReviewBudget` |
| 构造校验 | `__post_init__` | `compact constructor` |
| 停止条件 | `ValueError` | `IllegalArgumentException` |
| 不等价处 | `对象不自动计时` | `record同样不自动终止线程` |

## 1.5 动手实验

- **正常/边界实验：** 创建60、80、90三个预算并断言成功；保存输出和退出码。 保存命令、环境、退出码、raw、owner与限制。
- **破坏实验：** 把条件改成`and`，运行预算测试应让30分钟错误通过并使新增负测变红；恢复后用diff确认。 记录哪个测试变红、失败证明什么、恢复步骤，并再次运行确认绿色。

---

# 知识单元 2：R-PROTO、R-ROS、M、S、P、N证据分账——“测试灯照到哪一层，结论就只能写到哪一层”

## 2.0 运行验证（本机实测输出）

**实际发生了什么：** fresh全量44/44为M；静态14个Python文件、static_issues=0与compileall为S；工具可执行文件存在，但没有W07协议raw和ROS Topic raw。

**证明了什么：** 当前参考合同和静态边界可复核，并能区分旧报告41项与当前44项的快照漂移。

**没有证明什么：** 不证明Broker、OPC UA Server、Modbus Simulator、ROS设备状态或生产OT运行。

## 2.1 开篇点题

**本单元教什么：** 把每个结论绑定主体、观察面、raw、命令和限制。

**递进：** 识别观察面 → 选择等级 → 绑定raw → 写未证明项。

**一句总结：** M和S不是低分，而是对证据照明范围的精确描述。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>六类证据：按观察面选，不按期待选</title>
<desc>真实协议、真实ROS、模型测试、静态检查、待验证和未完成必须分开</desc>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">六类证据：按观察面选，不按期待选</text>
<rect x="40" y="44" width="140" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="110" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">R-PROTO</text>
<text x="110" y="86" text-anchor="middle" font-size="11" fill="#185FA5">真实本地收发</text>
<text x="110" y="104" text-anchor="middle" font-size="11" fill="#185FA5">当前P</text>
<rect x="196" y="44" width="140" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="266" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">R-ROS</text>
<text x="266" y="86" text-anchor="middle" font-size="11" fill="#3B6D11">真实Topic输出</text>
<text x="266" y="104" text-anchor="middle" font-size="11" fill="#3B6D11">当前P</text>
<rect x="352" y="44" width="140" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="422" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">M / S</text>
<text x="422" y="86" text-anchor="middle" font-size="11" fill="#BA7517">44测试 / 静态0</text>
<text x="422" y="104" text-anchor="middle" font-size="11" fill="#BA7517">本轮已发生</text>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">P / N</text>
<text x="574" y="86" text-anchor="middle" font-size="11" fill="#534AB7">待验 / 未完成</text>
<text x="574" y="104" text-anchor="middle" font-size="11" fill="#534AB7">不能隐藏缺口</text>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">❌ mosquitto或ros2命令存在，不等于W07链路已经运行</text>
<text x="60" y="190" font-size="11" fill="#7A5A1E">失败关闭：缺少对应观察面时保持P，不用分数、截图或工具存在性补绿</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">Java对照：enum只封闭词表，附件哈希才连接事实</text>
<text x="60" y="270" font-size="11" fill="#534AB7">D07-U2：图中平级项不代表升级顺序</text>
</svg>

> 这张图想钉住：M和S不是低分，而是对证据照明范围的精确描述。

## 2.2 逐行拆解

#### 本单元代码锚点

```python
from enum import Enum
class Evidence(str, Enum):
    R_PROTO = 'R-PROTO'
    R_ROS = 'R-ROS'
    M = 'M'
    S = 'S'
    P = 'P'
    N = 'N'
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `from enum import Enum` | 使用封闭枚举，防止PASS、REAL等自由字符串漂移。 | 自由文本会让周统计不可比较。 |
| 2 | `class Evidence(str, Enum):` | 字符串枚举可安全写入Markdown和JSON。 | 普通常量无法校验成员资格。 |
| 3 | `    R_PROTO = 'R-PROTO'` | 协议网络收发单列观察面。 | 与M合并会把纯函数冒充Broker。 |
| 4 | `    R_ROS = 'R-ROS'` | ROS图和Topic原始输出单列。 | 字典投影不等于DDS发布。 |
| 5 | `    M = 'M'` | Fake、固定样本和内存端口属于M。 | 写成R会扩大结论。 |
| 6 | `    S = 'S'` | AST、compileall和人工审查属于S。 | 语法通过不能证明业务行为。 |
| 7 | `    P = 'P'` | 计划内但缺少运行证据时使用P。 | 用N代替P会逃避核心门槛。 |
| 8 | `    N = 'N'` | 确实未完成且无可用证据时使用N。 | 省略N会让空白被误读成通过。 |

### 简单案例

44项标准库测试通过，登记owner=指导者、level=M。

> **这一段想教会我什么**：证据主体和对象必须同时出现。

### 中等案例

`command -v mosquitto`成功，但没有固定Topic收发，R-PROTO仍P。

> **这一段想教会我什么**：工具可用性和目标链路是不同观察面。

### 困难案例

旧终审报告写41项，fresh输出为44项；保留两者时间，当前结论采用fresh raw。

> **这一段想教会我什么**：发现证据漂移时要版本化，不能挑更好看的数字。

## 2.3 知识点总结

- 证据等级绑定观察面
- 工具存在不等于链路运行
- 旧报告不能覆盖fresh raw
- 每个R标签必须有附件
- 核心缺口用P而非N

## 2.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 等级词表 | `Enum` | `enum` |
| 证据记录 | `frozen dataclass` | `record` |
| 附件 | `path/hash` | `URI + digest` |
| 不等价处 | `Enum不验证事实` | `Java enum也不执行命令` |

## 2.5 动手实验

- **正常/边界实验：** 把fresh 44/M、static 0/S、W07 ROS/P分别写入证据表并附命令。 保存命令、环境、退出码、raw、owner与限制。
- **破坏实验：** 故意把44项写成R-PROTO，运行证据审查应报观察面不匹配；恢复为M并diff。 记录哪个测试变红、失败证明什么、恢复步骤，并再次运行确认绿色。

---

# 知识单元 3：11字段Canonical合同与Anti-corruption Layer——“三种协议说不同方言，进业务门前必须换成同一张表”

## 3.0 运行验证（本机实测输出）

**实际发生了什么：** ContractTests 10项全部通过；静态检查确认冻结字段；MQTT、OPC UA、Modbus都只在Fallback输入上归一化。

**证明了什么：** 11字段、时间戳、枚举、有限温度和round-trip合同在参考副本中可执行。

**没有证明什么：** 不证明真实协议数据完整，也不证明跨语言序列化或Schema迁移已运行。

## 3.1 开篇点题

**本单元教什么：** 把协议细节留在Adapter，把业务判断固定在WorkstationStatus。

**递进：** 协议快照 → 字段映射 → 合同校验 → Canonical状态。

**一句总结：** Anti-corruption Layer不是复制字段，而是阻断协议方言污染业务层。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>三种协议只进入一个Canonical合同</title>
<desc>MQTT、OPC UA、Modbus经各自Adapter汇入11字段WorkstationStatus</desc>
<defs><marker id="w07d07u3a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">三种协议只进入一个Canonical合同</text>
<rect x="40" y="44" width="132" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="106" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">MQTT</text>
<text x="106" y="86" text-anchor="middle" font-size="11" fill="#185FA5">Topic+JSON</text>
<text x="106" y="104" text-anchor="middle" font-size="11" fill="#185FA5">station匹配</text>
<line x1="174" y1="82" x2="192" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07d07u3a)"/>
<rect x="196" y="44" width="132" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="262" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">OPC UA</text>
<text x="262" y="86" text-anchor="middle" font-size="11" fill="#3B6D11">NodeId+DataValue</text>
<text x="262" y="104" text-anchor="middle" font-size="11" fill="#3B6D11">质量映射</text>
<line x1="330" y1="82" x2="348" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07d07u3a)"/>
<rect x="352" y="44" width="132" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="418" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">Modbus</text>
<text x="418" y="86" text-anchor="middle" font-size="11" fill="#BA7517">寄存器快照</text>
<text x="418" y="104" text-anchor="middle" font-size="11" fill="#BA7517">解码缩放</text>
<line x1="486" y1="82" x2="504" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07d07u3a)"/>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">Canonical</text>
<text x="574" y="86" text-anchor="middle" font-size="11" fill="#534AB7">11字段合同</text>
<text x="574" y="104" text-anchor="middle" font-size="11" fill="#534AB7">统一业务门</text>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">❌ 缺寄存器时拿旧温度补齐，会伪造完整快照</text>
<text x="60" y="190" font-size="11" fill="#7A5A1E">任一步失败都停止；不得越过失败节点继续制造下游副作用</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">Java对照：协议DTO与领域record分离，禁止字段别名渗透</text>
<text x="60" y="270" font-size="11" fill="#534AB7">D07-U3：箭头只表达这里真实存在的执行顺序</text>
</svg>

> 这张图想钉住：Anti-corruption Layer不是复制字段，而是阻断协议方言污染业务层。

## 3.2 逐行拆解

#### 本单元代码锚点

```python
EXPECTED_FIELDS = ('schema_version', 'station_id', 'event_id', 'sequence',
                   'source_timestamp', 'received_timestamp', 'operating_state',
                   'alarm_code', 'temperature_c', 'quality', 'source_protocol')
actual = tuple(WorkstationStatus.__dataclass_fields__)
if actual != EXPECTED_FIELDS:
    raise ValueError('WorkstationStatus contract drift')
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `EXPECTED_FIELDS = ('schema_version', 'station_id', 'event_id', 'sequence',` | 第一组冻结版本、身份、事件和顺序。 | 改名或换序会破坏序列化与跨协议一致性。 |
| 2 | `                   'source_timestamp', 'received_timestamp', 'operating_state',` | 第二组冻结双时间戳和设备状态。 | 合并成timestamp会失去来源与接收延迟。 |
| 3 | `                   'alarm_code', 'temperature_c', 'quality', 'source_protocol')` | 第三组冻结告警、温度、质量和来源协议。 | 删quality会让坏数据看起来可用。 |
| 4 | `actual = tuple(WorkstationStatus.__dataclass_fields__)` | 从实际dataclass读取字段顺序。 | 手写actual会让测试复制生产常量。 |
| 5 | `if actual != EXPECTED_FIELDS:` | 整组精确比较，禁止缺字段、别名和顺序漂移。 | 只检查subset会放过额外歧义字段。 |
| 6 | `    raise ValueError('WorkstationStatus contract drift')` | 稳定失败阻止漂移对象继续进入Gateway。 | 静默兼容会让不同Adapter产生不同业务对象。 |

### 简单案例

合法MQTT Payload被映射为11字段状态。

> **这一段想教会我什么**：业务层只消费统一合同，不读取Topic细节。

### 中等案例

OPC UA BadNoCommunication映射quality=BAD，仍进入统一质量门。

> **这一段想教会我什么**：协议状态码必须转成业务可判定字段。

### 困难案例

Modbus缺少寄存器101时拒绝整个快照，不用缓存值补洞。

> **这一段想教会我什么**：合同完整性优先于生成一条看似可用的数据。

## 3.3 知识点总结

- 字段名与顺序冻结
- 双时间戳不可合并
- 有限数值先校验
- 协议方言停在Adapter
- 缺字段失败关闭

## 3.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| Canonical记录 | `frozen dataclass` | `record` |
| 字段反射 | `__dataclass_fields__` | `RecordComponent` |
| 协议Adapter | `Protocol/类` | `interface实现` |
| 不等价处 | `注解不自动校验` | `record也需compact constructor` |

## 3.5 动手实验

- **正常/边界实验：** 运行ContractTests并核对10项与11字段顺序。 保存命令、环境、退出码、raw、owner与限制。
- **破坏实验：** 把`quality`改名为`status_quality`，字段冻结测试应变红；恢复后重新跑round-trip。 记录哪个测试变红、失败证明什么、恢复步骤，并再次运行确认绿色。

---

# 知识单元 4：MQTT Topic、QoS 1、Retained与LWT审计——“快递可以重复送，门牌、包裹和生产日期仍要分别核对”

## 4.0 运行验证（本机实测输出）

**实际发生了什么：** MqttTests 8项全部通过；动态M明确覆盖QoS1归一化、QoS3拒绝、duplicate决策、Retained旧消息判STALE和LWT连接语义。本机可找到mosquitto与mosquitto_pub，但未启动W07 Broker。

**证明了什么：** Fallback中Topic冻结、JSON校验、QoS1路径、QoS3拒绝、重复决策、Retained不提升新鲜度和LWT边界可执行。

**没有证明什么：** 源码允许QoS0/1/2，但QoS0/2没有专项动态测试；duplicate用例未断言save count或candidate；真实Broker、Session和证书仍P。

## 4.1 开篇点题

**本单元教什么：** 把路由、交付保证、新鲜度和连接状态拆成四个问题。

**递进：** Topic匹配 → Payload归一化 → Gateway幂等/新鲜度 → LWT单独解释。

**一句总结：** QoS 1允许重复；Retained保存最后消息；LWT只描述客户端连接异常。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>MQTT四种语义是平级约束</title>
<desc>Topic、QoS1、Retained、LWT分别回答路由、交付、保留和连接问题</desc>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">MQTT四种语义是平级约束</text>
<rect x="40" y="44" width="140" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="110" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">Topic</text>
<text x="110" y="86" text-anchor="middle" font-size="11" fill="#185FA5">冻结唯一模板</text>
<text x="110" y="104" text-anchor="middle" font-size="11" fill="#185FA5">station一致</text>
<rect x="196" y="44" width="140" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="266" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">QoS 1</text>
<text x="266" y="86" text-anchor="middle" font-size="11" fill="#3B6D11">至少一次</text>
<text x="266" y="104" text-anchor="middle" font-size="11" fill="#3B6D11">可能重复</text>
<rect x="352" y="44" width="140" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="422" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">Retained</text>
<text x="422" y="86" text-anchor="middle" font-size="11" fill="#BA7517">Broker保留</text>
<text x="422" y="104" text-anchor="middle" font-size="11" fill="#BA7517">仍查时间</text>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">LWT</text>
<text x="574" y="86" text-anchor="middle" font-size="11" fill="#534AB7">连接异常</text>
<text x="574" y="104" text-anchor="middle" font-size="11" fill="#534AB7">不等于设备故障</text>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">❌ retained=True不能把10分钟前的状态变新鲜</text>
<text x="60" y="190" font-size="11" fill="#7A5A1E">失败关闭：缺少对应观察面时保持P，不用分数、截图或工具存在性补绿</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">Java对照：MQTT回调先归一化，再交给单owner幂等门</text>
<text x="60" y="270" font-size="11" fill="#534AB7">D07-U4：图中平级项不代表升级顺序</text>
</svg>

> 这张图想钉住：QoS 1允许重复；Retained保存最后消息；LWT只描述客户端连接异常。

## 4.2 逐行拆解

#### 本单元代码锚点

```python
match = _MQTT_TOPIC.fullmatch(topic)
if match is None:
    raise ValueError('MQTT topic violates the frozen template')
if qos not in {0, 1, 2}:
    raise ValueError('MQTT QoS must be 0, 1, or 2')
raw = json.loads(payload)
normalized = dict(raw)
normalized['received_timestamp'] = received_timestamp.isoformat()
status = status_from_mapping(normalized)
if status.station_id != match.group('station_id'):
    raise ValueError('topic station differs from payload')
return MqttEnvelope(status=status, qos=qos, retained=retained)
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `match = _MQTT_TOPIC.fullmatch(topic)` | fullmatch要求整个Topic符合唯一模板。 | search会放过多余前后缀。 |
| 2 | `if match is None:` | 先处理路由失败。 | 先解析Payload会浪费资源并扩大攻击面。 |
| 3 | `    raise ValueError('MQTT topic violates the frozen template')` | 稳定异常暴露错误Topic。 | 静默丢弃会让生产者错误长期隐藏。 |
| 4 | `if qos not in {0, 1, 2}:` | 把实现允许集写成显式协议门。 | 只讲QoS 1会误以为实现拒绝0和2。 |
| 5 | `    raise ValueError('MQTT QoS must be 0, 1, or 2')` | 超出允许集稳定拒绝。 | 接受QoS 3会违反MQTT合同。 |
| 6 | `raw = json.loads(payload)` | JSON解析失败立即停止。 | 容错猜测可能把脏数据写入业务层。 |
| 7 | `normalized = dict(raw)` | 复制输入，避免修改调用者对象。 | 原地修改会制造跨回调副作用。 |
| 8 | `normalized['received_timestamp'] = received_timestamp.isoformat()` | 接收时间由Gateway侧可信时钟写入。 | 信任Payload接收时间会混淆延迟。 |
| 9 | `status = status_from_mapping(normalized)` | 统一合同负责字段、类型、时间和范围校验。 | 每个协议重复校验会产生语义漂移。 |
| 10 | `if status.station_id != match.group('station_id'):` | Topic身份必须与Payload身份一致。 | 省略会让station-B数据进入station-A路由。 |
| 11 | `    raise ValueError('topic station differs from payload')` | 在返回前失败，未产生Gateway副作用。 | 晚校验可能已经保存错误状态。 |
| 12 | `return MqttEnvelope(status=status, qos=qos, retained=retained)` | 把状态与传输元数据一起交给下游判断。 | 丢掉Retained会失去审计上下文。 |

### 简单案例

固定Topic和合法JSON归一化为MQTT状态。

> **这一段想教会我什么**：路由身份是合同的一部分。

### 中等案例

同一event_id因QoS1重复到达，第二次得到DUPLICATE；这一决策为M，但“零保存、零候选”只从早退源码得到S，计数专项仍P。

> **这一段想教会我什么**：交付重复要由业务幂等吸收。

### 困难案例

Retained旧消息通过Broker标志进入，但Gateway按source_timestamp判STALE。

> **这一段想教会我什么**：传输元数据不能覆盖业务新鲜度。

## 4.3 知识点总结

- Topic使用fullmatch
- Topic与Payload身份一致
- QoS1通过与QoS3拒绝为M；QoS0/2仅源码允许为S、专项为P
- duplicate决策为M；副作用计数仍P
- Retained仍查新鲜度
- LWT不证明设备故障

## 4.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 回调Envelope | `frozen dataclass` | `record` |
| Topic正则 | `re.fullmatch` | `Pattern.matcher.matches` |
| 幂等集合 | `set` | `Set` |
| 不等价处 | `Fallback无Broker` | `Java对象同样无网络证据` |

## 4.5 动手实验

- **正常/边界实验：** 运行8项MqttTests，保存duplicate、retained和LWT三类输出。 保存命令、环境、退出码、raw、owner与限制。
- **破坏实验：** 删掉Topic/Payload station比较，`test_topic_payload_station_mismatch_is_rejected`应变红；恢复并diff。 记录哪个测试变红、失败证明什么、恢复步骤，并再次运行确认绿色。

---

# 知识单元 5：OPC UA Read边界与localhost测试Write——“生产门只开观察窗；测试写入另走有三把锁的小门”

## 5.0 运行验证（本机实测输出）

**实际发生了什么：** OpcUaTests 10项全部通过；生产Adapter无write/write_value/set_value，远程和越界test-write被拒；本机没有opcua-client，也未运行Server。

**证明了什么：** Fallback Read映射、Bad质量、缺Node拒绝、写别名静态门和localhost allowlist策略可执行。

**没有证明什么：** 不证明真实DataValue、Subscription、证书、Session或网络Write。R-PROTO保持P。

## 5.1 开篇点题

**本单元教什么：** 生产读取能力与独立模拟器测试写入必须在类型和调用链上分离。

**递进：** DataValue质量 → Read归一化 → 生产无Write → 测试Write三重授权。

**一句总结：** localhost、NodeId allowlist和值边界缺一不可，而且测试Client永不进入Agent工具表。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>OPC UA职责分层：Read与测试Write不共用入口</title>
<desc>生产读取、Canonical质量门、业务只读、独立测试写入分层</desc>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">OPC UA职责分层：Read与测试Write不共用入口</text>
<rect x="40" y="44" width="600" height="36" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="60" y="67" font-size="12" font-weight="500" fill="#0C447C">生产Adapter</text>
<text x="210" y="67" font-size="11" fill="#185FA5">只接收Read/Subscription快照，不暴露写方法</text>
<rect x="40" y="90" width="600" height="36" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="60" y="113" font-size="12" font-weight="500" fill="#27500A">Canonical质量门</text>
<text x="210" y="113" font-size="11" fill="#3B6D11">Bad StatusCode映射BAD，缺Node失败关闭</text>
<rect x="40" y="136" width="600" height="36" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="159" font-size="12" font-weight="500" fill="#633806">Gateway与Agent</text>
<text x="210" y="159" font-size="11" fill="#BA7517">只读状态、提出巡检候选，不写设备</text>
<rect x="40" y="182" width="600" height="36" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="205" font-size="12" font-weight="500" fill="#3C3489">独立测试Client</text>
<text x="210" y="205" font-size="11" fill="#534AB7">localhost + Node allowlist + bounds；当前网络运行P</text>
<rect x="40" y="240" width="600" height="44" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="258" font-size="12" font-weight="500" fill="#633806">❌ 把localhost测试Permit注册成Agent Tool会跨越安全边界</text>
<text x="60" y="276" font-size="11" fill="#7A5A1E">D07-U5：分层表示职责边界，不表示上层可以绕过下层授权</text>
</svg>

> 这张图想钉住：localhost、NodeId allowlist和值边界缺一不可，而且测试Client永不进入Agent工具表。

## 5.2 逐行拆解

#### 本单元代码锚点

```python
hostname = urlparse(endpoint).hostname
if hostname not in {'localhost', '127.0.0.1', '::1'}:
    raise PermissionError('localhost-only')
if node_id not in self._allowlist:
    raise PermissionError('node not allowlisted')
minimum, maximum = self._allowlist[node_id]
if isinstance(value, bool) or not minimum <= float(value) <= maximum:
    raise ValueError('value outside allowed bounds')
return LocalWritePermit(endpoint, node_id, float(value))
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `hostname = urlparse(endpoint).hostname` | 只解析hostname，不用字符串contains判断。 | `localhost.evil`可能骗过模糊比较。 |
| 2 | `if hostname not in {'localhost', '127.0.0.1', '::1'}:` | 精确允许三个loopback名称。 | 放宽到内网地址会接近生产控制面。 |
| 3 | `    raise PermissionError('localhost-only')` | 第一把锁失败即停止，尚未生成Permit。 | 继续校验会泄露Node allowlist信息。 |
| 4 | `if node_id not in self._allowlist:` | 第二把锁限定测试Node。 | 任意Node写会触碰生产参数。 |
| 5 | `    raise PermissionError('node not allowlisted')` | 稳定权限错误便于负测。 | 返回False容易被调用者忽略。 |
| 6 | `minimum, maximum = self._allowlist[node_id]` | 边界值来自明确allowlist配置。 | 硬编码全局范围无法区分Node。 |
| 7 | `if isinstance(value, bool) or not minimum <= float(value) <= maximum:` | 拒绝bool并验证数值范围。 | Python中bool是int子类，可能被误当0/1。 |
| 8 | `    raise ValueError('value outside allowed bounds')` | 越界在网络调用前失败。 | 晚校验会留下真实写副作用。 |
| 9 | `return LocalWritePermit(endpoint, node_id, float(value))` | 全部通过后才创建不可变许可。 | 先建Permit再校验会产生半授权对象。 |

### 简单案例

Good快照归一化为quality=GOOD。

> **这一段想教会我什么**：协议质量必须显式进入Canonical合同。

### 中等案例

BadNoCommunication映射BAD，Gateway不保存。

> **这一段想教会我什么**：能读到值不代表值可用。

### 困难案例

远程endpoint、未知Node和101.0分别在三道门失败，未调用网络写。

> **这一段想教会我什么**：安全授权需要分层且失败前无副作用。

## 5.3 知识点总结

- 生产Adapter不公开Write
- Bad质量不可保存
- 测试Write独立类型
- localhost精确匹配
- 授权先于副作用

## 5.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| URI解析 | `urlparse` | `URI.getHost` |
| Node allowlist | `dict` | `Map<NodeId, Range>` |
| 许可对象 | `frozen dataclass` | `record Permit` |
| 不等价处 | `Permit不执行网络写` | `Java record也不是安全沙箱` |

## 5.5 动手实验

- **正常/边界实验：** 运行10项OpcUaTests，确认生产无写方法和三重授权负测。 保存命令、环境、退出码、raw、owner与限制。
- **破坏实验：** 把hostname判断改成`'localhost' in endpoint`，远程伪装地址负测应变红；恢复并重新静态检查。 记录哪个测试变红、失败证明什么、恢复步骤，并再次运行确认绿色。

---

# 知识单元 6：Modbus地址、寄存器解码与localhost只读——“四个16位格子像量杯；少一个、顺序错一个都不能猜”

## 6.0 运行验证（本机实测输出）

**实际发生了什么：** ModbusTests 6项全部通过；固定big-byte/big-word向量解码72.5，已构造Snapshot的远程host、缺寄存器、非uint16和未知枚举均拒绝；本机无modpoll/mbpoll。

**证明了什么：** 内存快照字段门、完整性、uint16门、固定字序向量和枚举映射可执行；远程host用例未发生网络I/O。

**没有证明什么：** 交换word、signedness、缩放、真实Client请求前门、Modbus TCP连接、Unit ID、PDU地址、超时重试或真实PLC均P；R-PROTO保持P。

## 6.1 开篇点题

**本单元教什么：** 冻结地址表、字顺序、类型、缩放和单位，再允许生成Canonical状态。

**递进：** host门 → 寄存器完整性 → uint16 → word解码 → 枚举映射。

**一句总结：** holding register协议上可写，不代表你的Adapter必须或应该暴露写能力。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>Modbus只读快照：先验证，再解码</title>
<desc>localhost快照按固定地址、uint16、字序和枚举依次处理</desc>
<defs><marker id="w07d07u6a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">Modbus只读快照：先验证，再解码</text>
<rect x="40" y="44" width="132" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="106" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">localhost</text>
<text x="106" y="86" text-anchor="middle" font-size="11" fill="#185FA5">拒绝远程host</text>
<text x="106" y="104" text-anchor="middle" font-size="11" fill="#185FA5">仅Snapshot字段门</text>
<line x1="174" y1="82" x2="192" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07d07u6a)"/>
<rect x="196" y="44" width="132" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="262" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">100～103</text>
<text x="262" y="86" text-anchor="middle" font-size="11" fill="#3B6D11">四寄存器齐全</text>
<text x="262" y="104" text-anchor="middle" font-size="11" fill="#3B6D11">缺一即停</text>
<line x1="330" y1="82" x2="348" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07d07u6a)"/>
<rect x="352" y="44" width="132" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="418" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">uint16+字序</text>
<text x="418" y="86" text-anchor="middle" font-size="11" fill="#BA7517">100 high/101 low</text>
<text x="418" y="104" text-anchor="middle" font-size="11" fill="#BA7517">72.5向量</text>
<line x1="486" y1="82" x2="504" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07d07u6a)"/>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">Canonical</text>
<text x="574" y="86" text-anchor="middle" font-size="11" fill="#534AB7">state/alarm/温度</text>
<text x="574" y="104" text-anchor="middle" font-size="11" fill="#534AB7">只读输出</text>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">❌ 文档40001与PDU offset 0若混用，可能整体错一位</text>
<text x="60" y="190" font-size="11" fill="#7A5A1E">任一步失败都停止；不得越过失败节点继续制造下游副作用</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">Java对照：ByteBuffer必须显式ByteOrder，不能依赖平台默认</text>
<text x="60" y="270" font-size="11" fill="#534AB7">D07-U6：箭头只表达这里真实存在的执行顺序</text>
</svg>

> 这张图想钉住：holding register协议上可写，不代表你的Adapter必须或应该暴露写能力。

## 6.2 逐行拆解

#### 本单元代码锚点

```python
if snapshot.host not in {'localhost', '127.0.0.1', '::1'}:
    raise PermissionError('Modbus fallback is localhost-only')
missing = [a for a in (100, 101, 102, 103) if a not in snapshot.registers]
if missing:
    raise ValueError(f'missing Modbus registers: {missing}')
high = snapshot.registers[100]
low = snapshot.registers[101]
for value in (high, low):
    if not 0 <= value <= 0xFFFF:
        raise ValueError('Modbus register must be uint16')
temperature = struct.unpack('>f', struct.pack('>HH', high, low))[0]
state_map = {0: 'IDLE', 1: 'RUNNING', 2: 'ALARM', 3: 'STOPPED'}
alarm_map = {0: 'NONE', 1: 'TEMP_HIGH', 2: 'SENSOR_FAULT'}
try:
    operating_state = state_map[snapshot.registers[102]]
    alarm_code = alarm_map[snapshot.registers[103]]
except KeyError as exc:
    raise ValueError('unsupported Modbus enum register') from exc
return temperature, operating_state, alarm_code
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `if snapshot.host not in {'localhost', '127.0.0.1', '::1'}:` | 先把网络范围冻结为loopback。 | 远程地址会把教学代码带入生产OT风险。 |
| 2 | `    raise PermissionError('Modbus fallback is localhost-only')` | 权限错误发生在读取/解码之前。 | 晚拒绝可能已经触发网络副作用。 |
| 3 | `missing = [a for a in (100, 101, 102, 103) if a not in snapshot.registers]` | 一次计算四个必需地址的缺口。 | 逐个用默认值会拼出伪快照。 |
| 4 | `if missing:` | 完整性失败单独分支。 | 继续解码会抛难定位KeyError。 |
| 5 | `    raise ValueError(f'missing Modbus registers: {missing}')` | 错误包含缺失地址，便于定位映射表。 | 只写invalid无法复现。 |
| 6 | `high = snapshot.registers[100]` | 显式读取高字。 | 与低字互换会改变固定向量。 |
| 7 | `low = snapshot.registers[101]` | 显式读取低字。 | 依赖容器顺序会漂移。 |
| 8 | `for value in (high, low):` | 对两个字执行同一范围门。 | 只校验一个会漏非法寄存器。 |
| 9 | `    if not 0 <= value <= 0xFFFF:` | uint16边界来自寄存器宽度。 | 负数和超宽整数会进入pack。 |
| 10 | `        raise ValueError('Modbus register must be uint16')` | 越界在解码前失败。 | 依赖struct异常会丢失领域语义。 |
| 11 | `temperature = struct.unpack('>f', struct.pack('>HH', high, low))[0]` | 固定大端字节与高低字向量。 | 交换word、signedness或缩放仍需另做专项。 |
| 12 | `state_map = {0: 'IDLE', 1: 'RUNNING', 2: 'ALARM', 3: 'STOPPED'}` | 冻结状态枚举映射。 | 默认值会掩盖PLC合同漂移。 |
| 13 | `alarm_map = {0: 'NONE', 1: 'TEMP_HIGH', 2: 'SENSOR_FAULT'}` | 冻结报警枚举映射。 | 数字直接外泄会污染Canonical层。 |
| 14 | `try:` | 把未知枚举纳入显式失败路径。 | 无保护会泄漏普通KeyError。 |
| 15 | `    operating_state = state_map[snapshot.registers[102]]` | 地址102只解释为状态。 | 地址错位会让报警码冒充状态。 |
| 16 | `    alarm_code = alarm_map[snapshot.registers[103]]` | 地址103只解释为报警。 | 与102互换会生成伪状态。 |
| 17 | `except KeyError as exc:` | 捕获未知枚举键。 | 吞掉异常会伪造默认状态。 |
| 18 | `    raise ValueError('unsupported Modbus enum register') from exc` | 保留因果链并转为领域错误。 | 无from会丢定位线索。 |
| 19 | `return temperature, operating_state, alarm_code` | 全部门通过才返回三个工程量。 | 提前返回会跳过枚举门。 |

### 简单案例

固定向量100/101解码为72.5。

> **这一段想教会我什么**：已知向量是字序和浮点解释的最小合同。

### 中等案例

寄存器101缺失时列出缺口并停止。

> **这一段想教会我什么**：不完整快照不能用缓存猜测。

### 困难案例

已构造Snapshot的远程host即使数据完整也先拒绝；真实Client能否在I/O前拒绝仍为P，且Adapter源码无write_register/write_coil。

> **这一段想教会我什么**：数据正确不能抵消权限边界。

## 6.3 知识点总结

- 地址基准写入映射表
- 缺寄存器失败关闭
- uint16范围显式校验
- 字序不依赖平台
- 生产写方法为0

## 6.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 寄存器映射 | `Mapping[int,int]` | `Map<Integer,Integer>` |
| 二进制解码 | `struct` | `ByteBuffer` |
| 只读接口 | `无write方法` | `read-only interface` |
| 不等价处 | `内存快照无TCP` | `ByteBuffer也不证明PLC连接` |

## 6.5 动手实验

- **正常/边界实验：** 运行6项ModbusTests并手算固定向量地址/字序。 保存命令、环境、退出码、raw、owner与限制。
- **破坏实验：** 交换high/low，`test_local_snapshot_normalizes_known_vector`应变红；恢复后确认72.5。 记录哪个测试变红、失败证明什么、恢复步骤，并再次运行确认绿色。

---

# 知识单元 7：Equipment Gateway门序、Repository与审计——“先验票、再查时效、再查质量，最后才入库盖章”

## 7.0 运行验证（本机实测输出）

**实际发生了什么：** Gateway/Repository/Policy 10项全部通过；接受状态保存并审计，重复/乱序/陈旧/BAD不保存，JSONL一行一对象；ROS仅字典投影，psql未连接。

**证明了什么：** Fallback门序、幂等副作用、Repository Port、JSONL和Agent只读策略可执行。

**没有证明什么：** 不证明并发原子性、进程重启后的幂等恢复、真实ROS发布或PostgreSQL持久化。

## 7.1 开篇点题

**本单元教什么：** 拒绝路径也要审计，但只有全部门通过才保存和提交幂等状态。

**递进：** 幂等门 → 新鲜度门 → 质量门 → 保存/commit → 巡检候选。

**一句总结：** inspection_candidate是建议，不是自动导航、清警或恢复生产。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>Gateway处理顺序决定副作用边界</title>
<desc>幂等、新鲜度、质量、保存审计按顺序执行</desc>
<defs><marker id="w07d07u7a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">Gateway处理顺序决定副作用边界</text>
<rect x="40" y="44" width="132" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="106" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">幂等门</text>
<text x="106" y="86" text-anchor="middle" font-size="11" fill="#185FA5">event_id/sequence</text>
<text x="106" y="104" text-anchor="middle" font-size="11" fill="#185FA5">重复不重触发</text>
<line x1="174" y1="82" x2="192" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07d07u7a)"/>
<rect x="196" y="44" width="132" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="262" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">新鲜度门</text>
<text x="262" y="86" text-anchor="middle" font-size="11" fill="#3B6D11">source time</text>
<text x="262" y="104" text-anchor="middle" font-size="11" fill="#3B6D11">STALE不保存</text>
<line x1="330" y1="82" x2="348" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07d07u7a)"/>
<rect x="352" y="44" width="132" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="418" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">质量门</text>
<text x="418" y="86" text-anchor="middle" font-size="11" fill="#BA7517">GOOD才通过</text>
<text x="418" y="104" text-anchor="middle" font-size="11" fill="#BA7517">BAD不保存</text>
<line x1="486" y1="82" x2="504" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07d07u7a)"/>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">保存+审计</text>
<text x="574" y="86" text-anchor="middle" font-size="11" fill="#534AB7">Repository/JSONL</text>
<text x="574" y="104" text-anchor="middle" font-size="11" fill="#534AB7">候选≠执行</text>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">❌ 先save再查quality会把BAD状态写入仓库</text>
<text x="60" y="190" font-size="11" fill="#7A5A1E">任一步失败都停止；不得越过失败节点继续制造下游副作用</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">Java对照：单事务可同时提交状态、幂等键和审计事件</text>
<text x="60" y="270" font-size="11" fill="#534AB7">D07-U7：箭头只表达这里真实存在的执行顺序</text>
</svg>

> 这张图想钉住：inspection_candidate是建议，不是自动导航、清警或恢复生产。

## 7.2 逐行拆解

#### 本单元代码锚点

```python
idempotency = self._idempotency.classify(status)
if idempotency is not GatewayDecision.ACCEPTED:
    self._record(status, now, idempotency, 'IDEMPOTENCY_GATE')
    return GatewayResult(idempotency, status, False)
if not status.is_fresh(now, self._max_age_seconds):
    self._record(status, now, GatewayDecision.STALE, 'FRESHNESS_GATE')
    return GatewayResult(GatewayDecision.STALE, status, False)
if status.quality != 'GOOD':
    self._record(status, now, GatewayDecision.BAD_QUALITY, 'QUALITY_GATE')
    return GatewayResult(GatewayDecision.BAD_QUALITY, status, False)
self._repository.save(status)
self._idempotency.commit(status)
self._record(status, now, GatewayDecision.ACCEPTED, 'ALL_GATES_PASS')
inspection_candidate = status.operating_state == 'ALARM' or status.alarm_code != 'NONE'
return GatewayResult(GatewayDecision.ACCEPTED, status, inspection_candidate)
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `idempotency = self._idempotency.classify(status)` | 先分类重复和乱序。 | 先save会重复写库。 |
| 2 | `if idempotency is not GatewayDecision.ACCEPTED:` | 只有新事件继续。 | 反向条件会拒绝新事件。 |
| 3 | `    self._record(status, now, idempotency, 'IDEMPOTENCY_GATE')` | 源码记录拒绝审计；动态专项仍P。 | 静默拒绝会丢原因。 |
| 4 | `    return GatewayResult(idempotency, status, False)` | 重复/乱序在save前早退。 | 不早退会产生副作用。 |
| 5 | `if not status.is_fresh(now, self._max_age_seconds):` | 新鲜度在保存前检查。 | 过期状态会入库。 |
| 6 | `    self._record(status, now, GatewayDecision.STALE, 'FRESHNESS_GATE')` | 记录稳定STALE原因。 | 审计无法定位门。 |
| 7 | `    return GatewayResult(GatewayDecision.STALE, status, False)` | STALE动态证明不保存。 | 继续会误导Agent。 |
| 8 | `if status.quality != 'GOOD':` | 质量是独立门。 | 新鲜BAD仍不可用。 |
| 9 | `    self._record(status, now, GatewayDecision.BAD_QUALITY, 'QUALITY_GATE')` | BAD拒绝原因可静态核对。 | 原因会漂移。 |
| 10 | `    return GatewayResult(GatewayDecision.BAD_QUALITY, status, False)` | BAD动态证明不保存。 | 继续会污染仓库。 |
| 11 | `self._repository.save(status)` | 全部门通过后才写状态。 | 提前保存产生半提交。 |
| 12 | `self._idempotency.commit(status)` | 保存成功后提交幂等键。 | 先commit会吞事件。 |
| 13 | `self._record(status, now, GatewayDecision.ACCEPTED, 'ALL_GATES_PASS')` | 接受审计有动态证据。 | 成功路径失去追溯。 |
| 14 | `inspection_candidate = status.operating_state == 'ALARM' or status.alarm_code != 'NONE'` | 报警只生成建议。 | 直接执行会越权。 |
| 15 | `return GatewayResult(GatewayDecision.ACCEPTED, status, inspection_candidate)` | 返回决策、状态与候选。 | 不能把候选当动作。 |

### 简单案例

GOOD且新鲜的新事件保存一次并写ACCEPTED审计。

> **这一段想教会我什么**：成功路径也要能重算副作用。

### 中等案例

同event_id第二次到达记DUPLICATE为M；源码在save前早退为S，但repository调用次数专项仍P。

> **这一段想教会我什么**：幂等不是返回同结果，而是不重复业务副作用。

### 困难案例

若repository.save失败，幂等commit尚未发生；但当前内存链无跨存储事务，生产原子性仍P。

> **这一段想教会我什么**：要区分门序正确与真实事务已经证明。

## 7.3 知识点总结

- 拒绝审计为源码S；动态专项仍P
- 所有门在save前
- save后才commit幂等；跨存储事务仍P
- 候选不等于执行
- JSONL不冒充PostgreSQL

## 7.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| Port | `Protocol/抽象类` | `interface` |
| 门序 | `early return` | `guard clauses` |
| 事务 | `内存顺序` | `@Transactional` |
| 不等价处 | `JSONL无数据库事务` | `事务注解也需真实DB测试` |

## 7.5 动手实验

- **正常/边界实验：** 运行Gateway与RepositoryPolicy测试，核对10项及JSONL行。 保存命令、环境、退出码、raw、owner与限制。
- **破坏实验：** 把`repository.save`移到quality门前，BAD质量测试应发现状态被错误保存；恢复并diff。 记录哪个测试变红、失败证明什么、恢复步骤，并再次运行确认绿色。

---

# 知识单元 8：W07本地参考合同门——“本轮44项不能冒充历史Phase3 Gate A”

## 8.0 运行验证（本机实测输出）

**实际发生了什么：** fresh运行44/44、failure/error/skip=0、exit0，M；validate_static显示14个Python文件、static_issues=0、agent_industrial_write_paths=0，S；compileall exit0，S。

**证明了什么：** 当前指导者参考副本的动态合同、静态检查和编译检查达到W07本地参考合同门的M/S条件；六个已枚举工业写动作拒绝为M，手写零路径常量为S。

**没有证明什么：** 历史Phase3 Gate A=109（32+24+41+12）本轮未同环境fresh重建；零路径常量不覆盖未知别名、网络、Tool Registry、launch/container或cmd_vel部署。

## 8.1 开篇点题

**本单元教什么：** Gate输入必须包含计数、failure、error、skip、进程退出码和静态退出码。

**递进：** 测试raw → 静态raw → 编译raw → Policy动态拒绝 → 静态零路径 → 本地门。

**一句总结：** W07本地门已过；历史Phase3 Gate A只记账未fresh重建，Gate B仍P。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>W07本地参考合同门：证据与来源绑定</title>
<desc>44项动态、静态与编译raw、Policy动态拒绝和静态零路径分级合取</desc>
<defs><marker id="w07d07u8g" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">W07本地参考合同门：证据与来源绑定</text>
<rect x="40" y="48" width="156" height="64" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="118" y="72" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">动态M</text>
<text x="118" y="94" text-anchor="middle" font-size="11" fill="#185FA5">44/44，f/e/s=0</text>
<line x1="118" y1="114" x2="340" y2="150" stroke="#888780" stroke-width="1.5" marker-end="url(#w07d07u8g)"/>
<rect x="242" y="48" width="156" height="64" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="320" y="72" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">静态S</text>
<text x="320" y="94" text-anchor="middle" font-size="11" fill="#3B6D11">14文件，issues=0</text>
<line x1="320" y1="114" x2="340" y2="150" stroke="#888780" stroke-width="1.5" marker-end="url(#w07d07u8g)"/>
<rect x="444" y="48" width="156" height="64" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="522" y="72" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">Policy M / 常量S</text>
<text x="522" y="94" text-anchor="middle" font-size="11" fill="#BA7517">六拒绝≠全部署扫描</text>
<line x1="522" y1="114" x2="340" y2="150" stroke="#888780" stroke-width="1.5" marker-end="url(#w07d07u8g)"/>
<rect x="220" y="154" width="240" height="52" rx="12" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="340" y="185" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">W07本地门=M/S通过</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="250" font-size="12" font-weight="500" fill="#633806">旧报告41项只能作为历史记录；当前结论采用fresh 44项raw</text>
<text x="60" y="270" font-size="11" fill="#7A5A1E">D07-U8：所有硬项合取；缺一项就保持失败关闭</text>
</svg>

> 这张图想钉住：W07本地门已过；历史109未fresh重建，Phase3 Gate B仍P。

## 8.2 逐行拆解

#### 本单元代码锚点

```python
def w07_local_contract_gate(r):
    provenance_ok = r.owner == 'instructor_reference' and r.environment == 'Ubuntu24.04/Python3.12.3'
    tests_ok = r.tests == 44 and r.failed == r.errors == r.skipped == r.test_exit == 0 and all((r.test_command, r.test_raw_hash))
    static_ok = r.python_files == 14 and r.static_issues == r.static_exit == 0 and all((r.static_command, r.static_raw_hash))
    compile_ok = r.compile_exit == 0 and all((r.compile_command, r.compile_raw_hash))
    policy_ok = r.policy_denials == 6 and r.policy_level == 'M' and bool(r.policy_raw_hash)
    constant_ok = r.agent_industrial_write_paths == 0 and r.constant_level == 'S' and bool(r.static_raw_hash)
    checks = {'provenance': provenance_ok, 'tests': tests_ok, 'static': static_ok, 'compile': compile_ok, 'policy': policy_ok, 'constant': constant_ok}
    missing = tuple(name for name, ok in checks.items() if not ok)
    return (not missing, missing)
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def w07_local_contract_gate(r):` | 名字限制结论只属于W07参考合同。 | 叫Gate A会与历史109混账。 |
| 2 | `    provenance_ok = r.owner == 'instructor_reference' and r.environment == 'Ubuntu24.04/Python3.12.3'` | 绑定owner与环境。 | 学习者或另一环境raw会被误认。 |
| 3 | `    tests_ok = r.tests == 44 and r.failed == r.errors == r.skipped == r.test_exit == 0 and all((r.test_command, r.test_raw_hash))` | 计数、三类结果、exit、命令和raw同时合取。 | 任一裸数字都可手填假绿。 |
| 4 | `    static_ok = r.python_files == 14 and r.static_issues == r.static_exit == 0 and all((r.static_command, r.static_raw_hash))` | 静态读数绑定命令和raw。 | issues=0不能代表脚本成功。 |
| 5 | `    compile_ok = r.compile_exit == 0 and all((r.compile_command, r.compile_raw_hash))` | 编译S保留独立来源。 | 语法绿不能升级业务M。 |
| 6 | `    policy_ok = r.policy_denials == 6 and r.policy_level == 'M' and bool(r.policy_raw_hash)` | 六动作拒绝明确记M。 | 与静态常量混写会扩大证明范围。 |
| 7 | `    constant_ok = r.agent_industrial_write_paths == 0 and r.constant_level == 'S' and bool(r.static_raw_hash)` | 手写零路径只记S并复用静态raw。 | 裸0会冒充部署扫描。 |
| 8 | `    checks = {'provenance': provenance_ok, 'tests': tests_ok, 'static': static_ok, 'compile': compile_ok, 'policy': policy_ok, 'constant': constant_ok}` | 显式列出全部硬项。 | 隐藏条件会难以审计。 |
| 9 | `    missing = tuple(name for name, ok in checks.items() if not ok)` | 收集最小补救列表。 | 只返回False无法定位红灯。 |
| 10 | `    return (not missing, missing)` | 结果与缺口同时返回。 | 分数会隐藏致命项。 |

### 简单案例

owner/env、命令、raw哈希、44/44、static0、compile0、六动作拒绝M与零路径常量S全部齐全，W07本地门通过。

> **这一段想教会我什么**：通过要附完整输入而不是一句OK。

### 中等案例

测试44项全绿但static_exit=1，W07本地门失败并返回static。

> **这一段想教会我什么**：动态测试不能替代API静态边界。

### 困难案例

历史Phase3 Gate A=109与fresh W07=44并存；两者按owner、环境、命令和raw分账，不计算“112”。

> **这一段想教会我什么**：证据漂移需要可追溯，不需要篡改历史。

## 8.3 知识点总结

- failure/error/skip分列
- 所有进程exit入Gate
- Policy六动作拒绝M与手写零路径常量S分列
- 历史Phase3 109与fresh W07 44分账
- W07本地门不外推Phase3运行态

## 8.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| Gate输入 | `dataclass` | `record GateInput` |
| 合取 | `all/布尔表达式` | `Predicate.and` |
| 缺口 | `tuple` | `immutable List` |
| 不等价处 | `布尔值需raw支撑` | `Predicate也不能防手填` |

## 8.5 动手实验

- **正常/边界实验：** 复跑44项、static、compileall，并由脚本记录owner、环境、命令、退出码及raw哈希后输入W07本地门；禁止手填裸布尔。 保存命令、环境、退出码、raw、owner与限制。
- **破坏实验：** 删除`errors==0`条件并构造errors=1，Gate负测应变红；恢复完整合取。 记录哪个测试变红、失败证明什么、恢复步骤，并再次运行确认绿色。

---

# 知识单元 9：Gate B、Phase 3 partial/P与唯一W08入口——“合同检查过关，只代表车票印好了；列车还没有真正开”

## 9.0 运行验证（本机实测输出）

**实际发生了什么：** mosquitto、psql、ros2命令可找到；22:04:48 graph只有非W07的fake_robot与rosbag2_recorder，Topic只有parameter_events/rosout；无OPC UA/Modbus客户端。

**证明了什么：** 本机存在部分后续补验工具，并能确认当前W07协议→Gateway→ROS链未运行。

**没有证明什么：** 不证明R-PROTO、R-ROS、PostgreSQL、生产PLC、W05/W06运行门或Phase 3 passed。

## 9.1 开篇点题

**本单元教什么：** Phase3 Gate B必须同时复验W05传感器/TF/rosbag、W06 Nav2十路线三故障、W07真实协议与ROS链，以及Policy和部署旁路。

**递进：** W05运行面 → W06导航面 → W07协议与ROS面 → Policy与部署graph → Phase3。

**一句总结：** Gate B任一观察面为P，Phase 3只能写partial/P。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>Phase3 Gate B：三周运行证据与安全部署合取</title>
<desc>W05传感器、W06 Nav2、W07协议ROS及部署旁路必须同门复验；当前均未闭环</desc>
<defs><marker id="w07d07u9g" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">Phase3 Gate B：三周运行证据与安全部署合取</text>
<rect x="40" y="48" width="156" height="64" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="118" y="72" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">W05运行面</text>
<text x="118" y="94" text-anchor="middle" font-size="11" fill="#185FA5">sensor/TF/bag=P</text>
<line x1="118" y1="114" x2="340" y2="150" stroke="#888780" stroke-width="1.5" marker-end="url(#w07d07u9g)"/>
<rect x="242" y="48" width="156" height="64" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="320" y="72" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">W06 Nav2</text>
<text x="320" y="94" text-anchor="middle" font-size="11" fill="#3B6D11">10路线+3故障=P</text>
<line x1="320" y1="114" x2="340" y2="150" stroke="#888780" stroke-width="1.5" marker-end="url(#w07d07u9g)"/>
<rect x="444" y="48" width="156" height="64" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="522" y="72" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">W07+安全</text>
<text x="522" y="94" text-anchor="middle" font-size="11" fill="#BA7517">协议/ROS/部署=P</text>
<line x1="522" y1="114" x2="340" y2="150" stroke="#888780" stroke-width="1.5" marker-end="url(#w07d07u9g)"/>
<rect x="220" y="154" width="240" height="52" rx="12" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="340" y="185" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">Phase 3=partial/P</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="250" font-size="12" font-weight="500" fill="#633806">psql、mosquitto、ros2存在只是工具事实；PostgreSQL可选且不补协议门</text>
<text x="60" y="270" font-size="11" fill="#7A5A1E">D07-U9：所有硬项合取；缺一项就保持失败关闭</text>
</svg>

> 这张图想钉住：Gate B任一观察面为P，Phase 3只能写partial/P。

## 9.2 逐行拆解

#### 本单元代码锚点

```python
def phase3_gate_b(e):
    w05_ok = e.w05_level == 'R' and all((e.sensor_raw_hash, e.tf_raw_hash, e.rosbag_raw_hash))
    w06_ok = e.w06_level == 'R' and e.normal_routes == 10 and e.route_successes >= 9 and e.fault_cases == {'cancel', 'timeout', 'obstacle'} and bool(e.nav2_raw_hash)
    protocol_ok = e.protocol in {'MQTT', 'OPC_UA'} and e.protocol_level == 'R-PROTO' and bool(e.protocol_raw_hash)
    ros_ok = e.ros_level == 'R-ROS' and e.ros_topic == e.frozen_topic and e.ros_type == e.frozen_type and all((e.publisher_raw_hash, e.subscriber_raw_hash))
    policy_ok = e.policy_level == 'M' and bool(e.policy_raw_hash)
    deployment_ok = e.deployment_level == 'R' and all((e.graph_raw_hash, e.launch_raw_hash, e.container_raw_hash)) and not e.unapproved_publishers
    passed = all((w05_ok, w06_ok, protocol_ok, ros_ok, policy_ok, deployment_ok))
    return 'passed' if passed else 'partial/P'
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def phase3_gate_b(e):` | 明确这是三周运行门。 | 与W07本地合同门混用会假绿。 |
| 2 | `    w05_ok = e.w05_level == 'R' and all((e.sensor_raw_hash, e.tf_raw_hash, e.rosbag_raw_hash))` | 传感器、TF、bag三件套同门。 | 漏一项就无法复现实验输入。 |
| 3 | `    w06_ok = e.w06_level == 'R' and e.normal_routes == 10 and e.route_successes >= 9 and e.fault_cases == {'cancel', 'timeout', 'obstacle'} and bool(e.nav2_raw_hash)` | 冻结10路线、至少9成功和三故障Nav2 raw。 | 只跑Fallback会冒充导航运行。 |
| 4 | `    protocol_ok = e.protocol in {'MQTT', 'OPC_UA'} and e.protocol_level == 'R-PROTO' and bool(e.protocol_raw_hash)` | Phase3清单只接受真实MQTT或OPC UA运行raw。 | 工具存在或Modbus内存向量不能补门。 |
| 5 | `    ros_ok = e.ros_level == 'R-ROS' and e.ros_topic == e.frozen_topic and e.ros_type == e.frozen_type and all((e.publisher_raw_hash, e.subscriber_raw_hash))` | Topic名、类型、发布者与订阅者raw共同绑定。 | 手工同名publisher会假绿。 |
| 6 | `    policy_ok = e.policy_level == 'M' and bool(e.policy_raw_hash)` | 动态Policy拒绝单列硬项。 | 静态常量不能替代行为证据。 |
| 7 | `    deployment_ok = e.deployment_level == 'R' and all((e.graph_raw_hash, e.launch_raw_hash, e.container_raw_hash)) and not e.unapproved_publishers` | graph、launch、container和未知publisher共同审计旁路。 | 只有graph哈希不能证明无旁路。 |
| 8 | `    passed = all((w05_ok, w06_ok, protocol_ok, ros_ok, policy_ok, deployment_ok))` | 六组硬项严格合取。 | 一个Broker演示不能替代三周运行。 |
| 9 | `    return 'passed' if passed else 'partial/P'` | 缺项统一保持partial/P。 | 分数会掩盖安全红灯。 |

### 简单案例

即使W07本地Mosquitto真实收发完成，只要W05 sensor/TF/bag或W06 Nav2十路线三故障未同门复验，Gate B仍partial/P。

> **这一段想教会我什么**：一个真实观察面不能代替整条链。

### 中等案例

ROS Topic存在但来自手工publisher，不经过Gateway，证据不能满足目标链。

> **这一段想教会我什么**：Topic名相同不等于调用链相同。

### 困难案例

协议和ROS都绿，但部署中Agent可调用OPC UA Write，安全硬项红，Phase 3仍失败。

> **这一段想教会我什么**：安全权限不能被功能完成度抵消。

## 9.3 知识点总结

- R-PROTO与R-ROS分账
- W05运行面与W06 Nav2运行面是独立硬项
- raw哈希而非手填布尔
- 安全部署是硬项
- 唯一P0不等于补完Gate B

## 9.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 运行制品 | `path/hash` | `Path + MessageDigest` |
| 门禁 | `纯函数` | `domain service` |
| 总状态 | `字符串/Enum` | `enum PhaseStatus` |
| 不等价处 | `工具路径非运行证据` | `classpath依赖也非链路证据` |

## 9.5 动手实验

- **正常/边界实验：** 用当前W05/W06/W07运行raw均缺、W07 graph无目标节点的输入执行Gate B，确认返回partial/P并列出六组缺口。 保存命令、环境、退出码、raw、owner与限制。
- **破坏实验：** 只设置`protocol='MQTT'`但raw_hash为空；若Gate通过则负测必须变红，恢复双条件。 记录哪个测试变红、失败证明什么、恢复步骤，并再次运行确认绿色。

---

# 知识单元 10：三语周报、证据归档与真正休息——“专业周报不是把P藏起来，而是把下一步缩到一件事”

## 10.0 运行验证（本机实测输出）

**实际发生了什么：** 英语任务卡和视频oEmbed记录存在，但本地播放、字幕、3～5分钟周报、100～140词日志都未执行；指导者reference fresh对账不代表学习者口述。

**证明了什么：** 输出模板和自测问题已准备，可用于后续主动表达。

**没有证明什么：** 不证明英语听说、独立解释、学习者Git纪律或真正按时休息，均保持P/N。

## 10.1 开篇点题

**本单元教什么：** 用事实、设计、证据、失败路径、限制和唯一下一步组织周报。

**递进：** 中文事实 → 英文五段 → 保存路径 → 唯一P0 → 停止休息。

**一句总结：** 最诚实的周报是W07本地门通过、历史Phase3 Gate A=109未fresh重建、Gate B为P、Phase3 partial/P。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>周报四层：事实、边界、缺口、停止</title>
<desc>D07输出从可核对事实逐层压缩为一个下一动作</desc>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">周报四层：事实、边界、缺口、停止</text>
<rect x="40" y="44" width="600" height="36" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="60" y="67" font-size="12" font-weight="500" fill="#0C447C">事实</text>
<text x="210" y="67" font-size="11" fill="#185FA5">44/44=M；static0/compile0=S</text>
<rect x="40" y="90" width="600" height="36" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="60" y="113" font-size="12" font-weight="500" fill="#27500A">边界</text>
<text x="210" y="113" font-size="11" fill="#3B6D11">历史109未fresh重建；Agent只读</text>
<rect x="40" y="136" width="600" height="36" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="159" font-size="12" font-weight="500" fill="#633806">缺口</text>
<text x="210" y="159" font-size="11" fill="#BA7517">R-PROTO=P，R-ROS=P，Phase3=partial/P</text>
<rect x="40" y="182" width="600" height="36" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="205" font-size="12" font-weight="500" fill="#3C3489">停止</text>
<text x="210" y="205" font-size="11" fill="#534AB7">只留W08一个P0；英语输出后休息</text>
<rect x="40" y="240" width="600" height="44" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="258" font-size="12" font-weight="500" fill="#633806">❌ 视频oEmbed通过不等于本地播放、字幕或主动口述已完成</text>
<text x="60" y="276" font-size="11" fill="#7A5A1E">D07-U10：分层表示职责边界，不表示上层可以绕过下层授权</text>
</svg>

> 这张图想钉住：W07本地门通过不等于历史Phase3 Gate A已重建，更不等于Gate B通过。

## 10.2 逐行拆解

#### 本单元代码锚点

```python
def weekly_summary() -> tuple[str, ...]:
    return ('W07 local contract gate: 44 tests M; static/compile S',
            'Historical Phase3 Gate A: 109 record; not fresh rebuilt',
            'Phase3 Gate B: W05/W06/W07/deployment runtime P',
            'Phase 3: partial/P',
            'Safety: reference policy M/S; deployment P',
            'Next: one frozen W08 workstation-status rejection test')
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def weekly_summary() -> tuple[str, ...]:` | 固定周报顺序，避免只讲成功。 | 即兴汇报常漏限制和证据主体。 |
| 2 | `    return ('W07 local contract gate: 44 tests M; static/compile S',` | 先给W07本地门事实。 | 写Gate A会与历史109混账。 |
| 3 | `            'Historical Phase3 Gate A: 109 record; not fresh rebuilt',` | 保留历史而不冒充fresh。 | 直接算112会拼接不同快照。 |
| 4 | `            'Phase3 Gate B: W05/W06/W07/deployment runtime P',` | 主动暴露三周运行与部署缺口。 | 只说协议缺口会漏W05/W06。 |
| 5 | `            'Phase 3: partial/P',` | 给出唯一总状态。 | completed会与Gate B冲突。 |
| 6 | `            'Safety: reference policy M/S; deployment P',` | Policy与真实部署分账。 | 手写零路径不能外推系统。 |
| 7 | `            'Next: one frozen W08 workstation-status rejection test')` | 只留一个W08动作。 | 多个P0会扩张周日范围。 |

### 简单案例

30秒说出W07本地44/M、static/S、历史109未重建、Phase3 Gate B/P与总状态partial/P。

> **这一段想教会我什么**：周报从可核对数字开始。

### 中等案例

被问mosquitto已存在为何不算R-PROTO，回答缺启动命令和固定Topic raw。

> **这一段想教会我什么**：限制声明必须经得起具体追问。

### 困难案例

用3～5分钟同时解释只读边界、旧41与fresh44漂移、唯一W08 P0，然后停止。

> **这一段想教会我什么**：专业沟通要压缩复杂度而不抹掉不确定性。

## 10.3 知识点总结

- 先事实后解释
- 已证明与未证明同等显眼
- 英语输出无raw保持P
- 只留一个下一动作
- 保存后停止休息

## 10.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 口述骨架 | `tuple` | `immutable List` |
| 总状态 | `Enum/字符串` | `enum` |
| 证据附件 | `Path` | `Path` |
| 不等价处 | `模板不证明表达` | `Java集合也不证明口述完成` |

## 10.5 动手实验

- **正常/边界实验：** 按五段录制3～5分钟周报并保存时长、路径和100～140词日志。 保存命令、环境、退出码、raw、owner与限制。
- **破坏实验：** 故意把历史109写成fresh或删掉Gate B/P限制，请导师追问并判越级；恢复后用文本diff确认限制回归。 记录哪个测试变红、失败证明什么、恢复步骤，并再次运行确认绿色。

---
# 速查卡：W07工业协议与IT/OT周复盘

## 1. 最诚实的证据状态

```text
W07 reference tests=44/44, failure/error/skip=0, M
python_files=14, static_issues=0, compileall exit0, S
R-PROTO=P
R-ROS=P
PostgreSQL=optional P
W07 local reference contract gate=M/S passed
Historical Phase3 Gate A=109 (record only; not fresh rebuilt)
Phase3 Gate B=P
Phase 3=partial/P
English and learner timebox=P/N
```

## 2. 核心风险与实现映射

| 风险 | 失败关闭实现 | 当前证据 |
|---|---|---|
| 三协议产生三套业务对象 | 统一11字段WorkstationStatus | M/S |
| QoS1重复与乱序重触发 | event_id + sequence门 | M |
| Retained旧消息冒充新鲜 | source_timestamp新鲜度门 | M |
| LWT冒充设备故障 | 只映射连接状态 | M |
| Agent获得工业写权限 | Policy allowlist与API静态门 | M/S；部署P |
| JSONL冒充PostgreSQL | Repository证据分账 | JSONL=M；PostgreSQL=P |
| 字典投影冒充ROS | 要求真实Topic raw | R-ROS=P |

## 3. 工程铁律

1. 协议方言必须停在Adapter，业务层只见Canonical合同。
2. 生产OPC UA与Modbus Adapter保持只读；测试Write永不进入Agent工具表。
3. 陈旧和BAD不保存为M；重复/乱序decision为M、源码早退为S，副作用计数专项仍P。
4. W07本地门不能替代历史Phase3 Gate A的同环境重建，也不能替代Gate B的运行raw。
5. 周日只留一个P0，到90分钟无条件停止。

## 4. 常见错误

| 错误 | 正确处理 |
|---|---|
| mosquitto存在就写R-PROTO | 启动固定Broker并保存版本、pub/sub raw后再升级 |
| retained=True视为最新 | 仍检查source_timestamp |
| LWT视为PLC故障 | 只记客户端连接状态 |
| 本地测试Write注册给Agent | 保持独立Client与三重授权 |
| JSONL成功写成PostgreSQL完成 | 分账；真实DB仍为可选P |
| 旧报告41覆盖fresh44 | 两个快照都保留，当前Gate用fresh raw |

## 5. 关键命令

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_static.py
PYTHONPYCACHEPREFIX=/tmp/w07_codex_pycache python3 -m compileall -q industrial_gateway tests scripts
command -v mosquitto mosquitto_pub psql ros2
source /opt/ros/jazzy/setup.bash
ros2 node list
ros2 topic list -t
```

## 6. 导师最后追问

1. 为什么44/44只能记M？
2. QoS1重复与sequence乱序分别由什么识别？
3. Retained与LWT为什么都不能证明设备健康？
4. OPC UA本地测试Write为什么不能进入Gateway？
5. Modbus holding register可写，为什么本课程Adapter仍只读？
6. save与idempotency commit的顺序为什么重要？
7. W05、W06、W07与安全部署分别缺哪些raw，使Phase3 Gate B保持P？
8. 为什么旧41与fresh44都要保留？

## 7. 本机实测对账

| 项目 | 结果 | 证据等级 |
|---|---|---|
| W07 Fallback | 44/44，failure/error/skip=0 | M |
| 静态检查 | 14文件、issues=0、工业write paths=0 | S |
| compileall | exit 0 | S |
| MQTT工具 | mosquitto/pub存在 | 工具事实；R-PROTO=P |
| OPC UA/Modbus | 无客户端和网络raw | P |
| W07 ROS graph | 无Equipment Gateway状态Topic | P |
| PostgreSQL | psql 16.14、pg_isready接受；无应用schema/write/read/rollback raw | 可选P |

## 8. 尚未证明与唯一P0

尚未证明：学习者独立复盘；真实MQTT/OPC UA/Modbus网络；标准状态实际进入ROS 2；PostgreSQL真实事务；进程重启后的幂等；生产OT、设备制动、急停和恢复；W05/W06 Gate B；英语本地播放、字幕、口述与日志。

**唯一P0：** W08-D01先写一个最小失败测试：未知或不可信的WorkstationStatus不得进入Agent巡检决策；不要同时扩展协议安装和Agent权限。

到90分钟保存复盘、停止工作并休息。
