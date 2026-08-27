# W07_D01 导师逐单元指导版（Java 工程师迁移工业协议 · 大白话 + 证据审计）

> **配套文档**：W07_D01_ITOT、PLC、SCADA与Industrial_Edge边界、当日三向迁移详细教程、W07终审报告、标准库Fallback参考工程与英语任务卡。  
> **指导方式**：先按 R/M/S/P/N 对账，再从风险倒推职责；所有代码锚点逐行解释，所有失败先于副作用。  
> **学员画像**：有 Java/Python 工程经验，正在迁移 C++17、Ubuntu、ROS 2 与工业数据边界。  
> **硬性规则**：Agent只读状态或提出巡检候选；工业写、清联锁、复位物理E-stop、自动恢复生产与直接发布/cmd_vel的能力均为0。  
> **今日主题**：IT/OT、PLC、SCADA与Industrial Edge边界。

---

## 0. 本机实测情况说明（诚实声明，先看这里）

### 0.1 环境、主体与命令

```text
环境：WSL2 Ubuntu 24.04
Python：3.12.3
工作目录：共享 W07 参考实现副本
证据主体：指导者对参考实现的 fresh 环境对账
记录日期：2026-08-10
```

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -v
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_static.py
PYTHONPYCACHEPREFIX=/tmp/w07_d01d02_pycache python3 -m compileall -q industrial_gateway scripts tests
```

- unittest：Ran 44 tests in 0.030s，failure=0、error=0、skip=0、exit 0，记 M。
- validate_static：python_files=14、agent_industrial_write_paths=0、static_issues=0、exit 0，记 S。
- compileall：exit 0，记 S；只证明 Python 语法/字节码编译入口成立。
- `mosquitto`、`mosquitto_pub`、`psql`、`ros2` 命令可发现；本轮没有启动 W07 Broker、数据库或协议链，不能据此写 R。
- 当前 ROS graph 记录时间 2026-08-10T22:04:48+08:00：节点仅 `/industrial/fake_robot` 与 `/rosbag2_recorder`，话题仅 `/parameter_events`、`/rosout`；没有 W07 协议/Equipment Gateway 的 ROS 运行证据。

> 该结果只证明参考实现能在记录环境运行，不证明学习者能在关闭 AI 的条件下独立重建，也不证明真实 MQTT、PLC、SCADA、OPC UA、Modbus、ROS 2 或 PostgreSQL 链路已经运行。

### 0.2 冻结合同与安全边界

```text
OT设备/本地模拟输入
→ 协议Adapter（只读、标准化）
→ WorkstationStatus固定11字段
→ Equipment Gateway（合同/新鲜度/幂等/质量/审计）
→ 只读API或巡检候选

Agent工业写能力=0
Agent清联锁/复位E-stop/恢复生产能力=0
Agent直接/cmd_vel能力=0
```

> 这是目标权限合同；fresh M仅覆盖Policy枚举的六类拒绝，S仅覆盖手写write_paths常量与有限别名，/cmd_vel、未知别名、Tool Registry、网络和部署配置仍P。

### 0.3 实测汇总

| 实验 | 对应单元 | 证据 | 结果与限制 |
|---|---:|---:|---|
| 标准库测试 | 1～10 | M | 44/44；Fake/Fallback与固定输入，不经过真实协议网络 |
| 静态边界 | 1、6～10 | S | 14个Python文件；冻结字段、Topic与写路径表面 |
| compileall | 1～10 | S | exit 0；不证明业务结果或外部依赖 |
| 真实工业协议 | 全部 | P | 工具存在但未启动W07 Broker/Server/Simulator |
| ROS 2 W07链 | 7～10 | P | 当前graph无W07节点/话题 |
| PostgreSQL | 4、10 | P | psql存在不等于Repository已连接 |
| 学习者独立实现与英语输出 | 10 | P | 没有学习者raw、口述或日志 |

### 0.4 当前裁决

参考实现的合同、Fallback和静态边界可作为 M/S 教学基线；真实协议、ROS、数据库、生产OT与学习者独立能力仍为 P/N。Gate A可对账，Gate B仍P；任何“已部署”“已接PLC”“已完成工业协议集成”的说法都超过当前证据。

---


# 知识单元 1：IT与OT按故障后果分责——“先问故障会不会碰到物理过程，再决定代码该放哪一层”

## 1.0 运行验证（本机实测输出）

**实际发生了什么：** 参考测试 `test_agent_read_and_proposal_are_allowed` 与 `test_all_agent_industrial_writes_are_denied` 在44项套件中通过（M）；IT/OT拓扑文档完成静态审查（S）。

**证明了什么：** 纯Policy能稳定允许Agent读取/提议，并拒绝六类工业写或安全越权动作。

**没有证明什么：** 没有证明真实IT/OT网络分区、PLC联锁、DMZ、防火墙或生产部署存在。

## 1.1 开篇点题

**本单元教什么：** 用Actor/Action而不是网络位置判断责任，并让危险能力在策略入口失败关闭。

**递进：** 认识区域 → 列出Actor → 冻结Action → 默认拒绝 → 记录限制

**一句总结：** IT看数据与业务，OT守物理过程；Edge只做受控翻译，不做越权捷径。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>W07_D01 单元1 IT与OT按故障后果分责</title>
<desc>IT看数据与业务，OT守物理过程；Edge只做受控翻译，不做越权捷径。；四层各有职责与禁止项；Policy负向测试=M；真实网络、PLC和联锁=P</desc>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">IT看数据与业务，OT守物理过程；Edge只做受控翻译，不做越权捷径。</text>
<rect x="40" y="44" width="600" height="34" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="60" y="66" font-size="12" font-weight="500" fill="#0C447C">OT</text>
<text x="205" y="66" font-size="11" fill="#185FA5">设备控制与安全联锁</text>
<text x="435" y="66" font-size="11" fill="#185FA5">边界：上层不得复位</text>
<rect x="40" y="88" width="600" height="34" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="60" y="110" font-size="12" font-weight="500" fill="#27500A">Edge</text>
<text x="205" y="110" font-size="11" fill="#3B6D11">协议适配与标准化</text>
<text x="435" y="110" font-size="11" fill="#3B6D11">边界：只读和审计</text>
<rect x="40" y="132" width="600" height="34" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="154" font-size="12" font-weight="500" fill="#633806">IT</text>
<text x="205" y="154" font-size="11" fill="#BA7517">API与业务编排</text>
<text x="435" y="154" font-size="11" fill="#BA7517">边界：只读或提议</text>
<rect x="40" y="176" width="600" height="34" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="198" font-size="12" font-weight="500" fill="#3C3489">Agent</text>
<text x="205" y="198" font-size="11" fill="#534AB7">获取状态/巡检候选</text>
<text x="435" y="198" font-size="11" fill="#534AB7">边界：无工业写工具</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="250" font-size="12" font-weight="500" fill="#633806">禁止跨层：云API或Agent直接写PLC、清联锁或恢复生产</text>
<text x="60" y="270" font-size="11" fill="#7A5A1E">当前证据：Policy负向测试=M；真实网络、PLC和联锁=P</text>
</svg>

> 这张图想钉住：IT看数据与业务，OT守物理过程；Edge只做受控翻译，不做越权捷径。

## 1.2 逐行拆解

#### 本单元代码锚点

以下是参考实现 `industrial_gateway/policy.py` 的核心片段；它是本单元的核心片段，依赖参考工程中已导入的类型与常量。

```python
class IndustrialBoundaryPolicy:
    _ALLOWED = frozenset({
        (Actor.AGENT, IndustrialAction.GET_WORKSTATION_STATUS),
        (Actor.AGENT, IndustrialAction.PROPOSE_INSPECTION),
    })
    def decide(self, actor, action):
        if (actor, action) in self._ALLOWED:
            return PolicyDecision(True, 'ALLOW_READ_OR_PROPOSAL')
        return PolicyDecision(False, 'DENY_INDUSTRIAL_WRITE_OR_SCOPE')
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `class IndustrialBoundaryPolicy:` | 把授权集中成单一领域对象。 | 散落判断会形成旁路。 |
| 2 | `    _ALLOWED = frozenset({` | 不可变allowlist只列允许边。 | 改成denylist可能漏掉未来新动作。 |
| 3 | `        (Actor.AGENT, IndustrialAction.GET_WORKSTATION_STATUS),` | Agent只能获取冻结状态。 | 删掉后Agent连只读状态也不可用。 |
| 4 | `        (Actor.AGENT, IndustrialAction.PROPOSE_INSPECTION),` | 巡检只能是候选，仍无控制权。 | 换成自动执行会跨越审批边界。 |
| 5 | `    })` | 关闭集合边界，后续默认拒绝。 | 把集合改可变会让运行期权限漂移。 |
| 6 | `    def decide(self, actor, action):` | 输入Actor与Action，避免自然语言授权。 | 把字符串直接传模型会产生解析歧义。 |
| 7 | `        if (actor, action) in self._ALLOWED:` | 先查allowlist，不调用任何Adapter。 | 先调用再授权会留下副作用。 |
| 8 | `            return PolicyDecision(True, 'ALLOW_READ_OR_PROPOSAL')` | 允许时返回稳定原因码。 | 只返回True会丢失审计语义。 |
| 9 | `        return PolicyDecision(False, 'DENY_INDUSTRIAL_WRITE_OR_SCOPE')` | 未知和危险动作统一失败关闭。 | 默认允许会把未知动作放行。 |

### 简单案例

Agent请求GET_WORKSTATION_STATUS，策略返回允许；它只能得到标准状态。

> **这一段想教会我什么**：最小权限应由可枚举能力表达，而不是提示词承诺。

### 中等案例

Agent提出巡检候选，候选进入后续人工/业务与W06受控导航边界。

> **这一段想教会我什么**：“提议”与“执行”必须是两个权限域。

### 困难案例

请求WRITE_PLC、RESET_ESTOP或RESTORE_PRODUCTION时，在协议调用前稳定拒绝并审计。

> **这一段想教会我什么**：工业安全靠不存在的能力和失败关闭策略，而不是模型自律。

## 1.3 知识点总结

- 按故障后果区分IT/OT。
- Edge不是透明网桥。
- Agent的工业写边必须为0。
- 安全联锁独立于业务服务。
- 真实网络证据必须另行补验。

## 1.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 不可变allowlist | frozenset | EnumSet |
| 策略结果 | frozen dataclass | record |
| 统一入口 | Policy对象 | AuthorizationService |
| 不等价处 | 类型注解不强制部署 | Spring Bean也不证明防火墙 |

## 1.5 动手实验

- **正常/边界实验：** 复跑 `RepositoryPolicyTests`，核对Agent两项允许、六项危险动作拒绝，并保存测试名、退出码、owner=M与限制。
- **破坏实验：** 临时把 `WRITE_PLC` 加入 `_ALLOWED`；预期 `test_all_agent_industrial_writes_are_denied` 变红。恢复后重跑，并用 `git diff -- policy.py` 确认无残留。

---

# 知识单元 2：PLC Scan Cycle与软件模型边界——“扫描模型能帮你理解顺序，但它不是一台PLC”

## 2.0 运行验证（本机实测输出）

**实际发生了什么：** W07参考工程没有PLC Runtime、Ladder/ST程序或专项Scan Cycle测试；本单元只有教程/代码静态审查（S），真实PLC为P/N。

**证明了什么：** 可以审查“输入快照→确定性逻辑→输出快照”的模型是否自洽。

**没有证明什么：** 不证明任务周期、I/O映像、硬件故障安全、认证或生产PLC行为。

## 2.1 开篇点题

**本单元教什么：** 理解扫描顺序和确定性，同时守住“软件模型不冒充PLC Runtime”的证据边界。

**递进：** 输入快照 → 逻辑求值 → 输出快照 → 下一周期；再加入质量失败

**一句总结：** 一次扫描只消费一份输入快照；Agent建议永远不能成为安全输入。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>W07_D01 单元2 PLC Scan Cycle与软件模型边界</title>
<desc>一次扫描只消费一份输入快照；Agent建议永远不能成为安全输入。；风险：把REST重试、Agent建议或旧GOOD值直接搬进安全输出逻辑；证据边界：当前仅S/P；没有真实PLC、周期抖动或I/O raw</desc>
<defs><marker id="w07_d01u2a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">一次扫描只消费一份输入快照；Agent建议永远不能成为安全输入。</text>
<rect x="40" y="44" width="132" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="106" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">读输入</text>
<text x="106" y="86" text-anchor="middle" font-size="11" fill="#185FA5">guard/estop/start</text>
<text x="106" y="104" text-anchor="middle" font-size="11" fill="#185FA5">同一快照</text>
<rect x="196" y="44" width="132" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="262" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">执行逻辑</text>
<text x="262" y="86" text-anchor="middle" font-size="11" fill="#3B6D11">确定性纯函数</text>
<text x="262" y="104" text-anchor="middle" font-size="11" fill="#3B6D11">无网络重试</text>
<rect x="352" y="44" width="132" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="418" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">更新输出</text>
<text x="418" y="86" text-anchor="middle" font-size="11" fill="#BA7517">motor_enable</text>
<text x="418" y="104" text-anchor="middle" font-size="11" fill="#BA7517">失败时false</text>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">下一周期</text>
<text x="574" y="86" text-anchor="middle" font-size="11" fill="#534AB7">重新采样</text>
<text x="574" y="104" text-anchor="middle" font-size="11" fill="#534AB7">不沿用脏值</text>
<line x1="174" y1="82" x2="192" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d01u2a)"/>
<line x1="330" y1="82" x2="348" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d01u2a)"/>
<line x1="486" y1="82" x2="504" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d01u2a)"/>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">风险：把REST重试、Agent建议或旧GOOD值直接搬进安全输出逻辑</text>
<text x="60" y="190" font-size="11" fill="#7A5A1E">失败时停止在当前门前，不允许先产生副作用再补校验</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">证据：当前仅S/P；没有真实PLC、周期抖动或I/O raw</text>
<text x="60" y="270" font-size="11" fill="#534AB7">Java 对照也必须保留协议层与业务层的不等价边界</text>
</svg>

> 这张图想钉住：一次扫描只消费一份输入快照；Agent建议永远不能成为安全输入。

## 2.2 逐行拆解

#### 本单元代码锚点

以下是教学最小模型；非参考工程运行代码；它是本单元的核心片段，依赖参考工程中已导入的类型与常量。

```python
def scan_once(guard_closed, estop_healthy, start_request):
    inputs_ok = guard_closed and estop_healthy
    if not inputs_ok:
        return False
    if not start_request:
        return False
    return True
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def scan_once(guard_closed, estop_healthy, start_request):` | 把一次扫描的三个输入显式带入。 | 读取全局变量会混入不同时间的值。 |
| 2 | `    inputs_ok = guard_closed and estop_healthy` | 先合并安全相关输入。 | 用or会在任一条件真时误放行。 |
| 3 | `    if not inputs_ok:` | 任何安全输入失败就进入失败分支。 | 删掉会继续评估并可能输出True。 |
| 4 | `        return False` | 失败关闭，不保留上次True。 | 返回旧值会把故障隐藏。 |
| 5 | `    if not start_request:` | 启动请求单独检查，便于区分原因。 | 省略后设备可能无请求启动。 |
| 6 | `        return False` | 没有请求时输出保持False。 | 改成True会制造自动启动。 |
| 7 | `    return True` | 只有全部条件满足才允许模型输出True。 | 提前return True会绕过安全条件。 |

### 简单案例

门闭合、E-stop健康、启动请求为真，模型输出True。

> **这一段想教会我什么**：纯函数可以建立确定性直觉，但结论只属于模型。

### 中等案例

门打开或E-stop不健康，输出False；不沿用上一周期True。

> **这一段想教会我什么**：安全相关输出需要明确失败策略，不能靠缓存猜。

### 困难案例

上层收到旧SCADA RUNNING值，仍不得把它写成PLC start_request。

> **这一段想教会我什么**：观测链与控制链必须物理和权限上分离。

## 2.3 知识点总结

- 扫描使用一致输入快照。
- 失败关闭优先于可用性。
- 网络重试不等于扫描语义。
- Agent不进入安全输入。
- 模型证据保持S/P。

## 2.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 输入快照 | frozen dataclass | record |
| 纯扫描函数 | 普通函数 | static pure method |
| 输出状态 | bool/Enum | boolean/enum |
| 不等价处 | Python循环不是PLC Task | ScheduledExecutor也不是PLC Runtime |

## 2.5 动手实验

- **正常/边界实验：** 把真值表保存为计划中的模型测试，覆盖8种输入组合；若尚未执行，证据标P，不写“已通过PLC测试”。
- **破坏实验：** 临时把 `and` 改为 `or`，预期“门开时必须False”测试变红；恢复并diff。该实验只能证明模型规则，不升级为PLC证据。

---

# 知识单元 3：SCADA、HMI、Alarm与Historian分责——“告警被看见，不等于故障被清除，更不等于设备已经安全”

## 3.0 运行验证（本机实测输出）

**实际发生了什么：** 参考工程无SCADA/HMI/Historian运行或专项测试；`WorkstationStatus`告警字段和质量/时间规则在合同测试中通过（M），真实系统仍P。

**证明了什么：** 标准对象能区分状态、alarm_code、quality与双时间戳。

**没有证明什么：** 不证明Alarm Ack、Historian查询、HMI显示或现场处置流程。

## 3.1 开篇点题

**本单元教什么：** 把显示、确认、历史记录和控制结果拆成不同事实，防止UI语义越权。

**递进：** 设备状态 → 告警视图 → 人员确认 → 历史证据；安全处置另链

**一句总结：** Ack只表示“人看到了”，绝不能偷偷改写设备状态。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>W07_D01 单元3 SCADA、HMI、Alarm与Historian分责</title>
<desc>Ack只表示“人看到了”，绝不能偷偷改写设备状态。；四项为平级比较，不表示升级关系；合同字段=M；真实SCADA、Ack和Historian=P</desc>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">Ack只表示“人看到了”，绝不能偷偷改写设备状态。</text>
<rect x="40" y="44" width="132" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="106" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">PLC状态</text>
<text x="106" y="86" text-anchor="middle" font-size="11" fill="#185FA5">物理逻辑结果</text>
<text x="106" y="104" text-anchor="middle" font-size="11" fill="#185FA5">OT事实</text>
<rect x="196" y="44" width="132" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="262" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">SCADA/HMI</text>
<text x="262" y="86" text-anchor="middle" font-size="11" fill="#3B6D11">监视与操作界面</text>
<text x="262" y="104" text-anchor="middle" font-size="11" fill="#3B6D11">非安全证明</text>
<rect x="352" y="44" width="132" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="418" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">Alarm Ack</text>
<text x="418" y="86" text-anchor="middle" font-size="11" fill="#BA7517">人已确认看到</text>
<text x="418" y="104" text-anchor="middle" font-size="11" fill="#BA7517">不等于Clear</text>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">Historian</text>
<text x="574" y="86" text-anchor="middle" font-size="11" fill="#534AB7">带时间的历史</text>
<text x="574" y="104" text-anchor="middle" font-size="11" fill="#534AB7">可能已过期</text>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">禁止混同：用界面绿色、Ack或数据库最后一行推断设备安全</text>
<text x="60" y="190" font-size="11" fill="#7A5A1E">四张卡是不同职责或证据面，不存在“越往右越高级”</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">当前边界：合同字段=M；真实SCADA、Ack和Historian=P</text>
<text x="60" y="270" font-size="11" fill="#534AB7">选择依据是“要证明什么”，不是“哪个名词更像生产系统”</text>
</svg>

> 这张图想钉住：Ack只表示“人看到了”，绝不能偷偷改写设备状态。

## 3.2 逐行拆解

#### 本单元代码锚点

以下是教学核心片段；使用冻结状态字段；它是本单元的核心片段，依赖参考工程中已导入的类型与常量。

```python
def needs_operator_attention(status, acknowledged):
    if status.operating_state != 'ALARM':
        return False
    if acknowledged:
        return False
    return True
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def needs_operator_attention(status, acknowledged):` | 函数只计算是否需要提醒，不发控制命令。 | 若函数顺便清警，会跨职责。 |
| 2 | `    if status.operating_state != 'ALARM':` | 先检查设备上报状态。 | 用alarm_code是否为空替代可能误判。 |
| 3 | `        return False` | 非告警不需要此类提醒。 | 返回控制动作会扩大权限。 |
| 4 | `    if acknowledged:` | Ack作为独立人机字段。 | 把Ack写回设备状态会伪造事实。 |
| 5 | `        return False` | 已看见后可取消重复提醒。 | 写成设备已安全会证据越界。 |
| 6 | `    return True` | 只有ALARM且未Ack才返回True。 | 忽略quality/time会提醒旧告警。 |

### 简单案例

GOOD且新鲜的ALARM、未Ack，界面显示待处理。

> **这一段想教会我什么**：显示层消费事实，但不拥有安全处置权。

### 中等案例

30秒前Historian最后值返回ALARM，界面显示年龄；Gateway按阈值可判stale。

> **这一段想教会我什么**：历史“最新一行”与实时状态是不同时间语义。

### 困难案例

Ack、维护工单和设备状态来自三系统，聚合时保留各自时间戳和来源。

> **这一段想教会我什么**：多源视图不能用一个更新时间抹平证据链。

## 3.3 知识点总结

- Ack不等于Clear。
- HMI颜色不证明安全。
- Historian最后值可能stale。
- 每个来源保留时间和质量。
- 控制权限留在OT。

## 3.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 告警视图 | frozen dataclass | record |
| 确认状态 | 独立字段 | separate acknowledgement entity |
| 历史端口 | Protocol | Repository interface |
| 不等价处 | 对象聚合不证明实时 | JPA latest也不证明fresh |

## 3.5 动手实验

- **正常/边界实验：** 为新鲜ALARM、已Ack、stale历史值分别写预期表；当前无SCADA运行时，结果必须标计划/P或纯模型M。
- **破坏实验：** 故意把 `acknowledged=True` 映射成 `operating_state='RUNNING'`；设计测试应变红。恢复后用diff确认状态与Ack仍分离。

---

# 知识单元 4：Industrial Edge离线职责——“断网时继续的是只读采集与审计，不是生产自动恢复”

## 4.0 运行验证（本机实测输出）

**实际发生了什么：** 当前没有厂商Industrial Edge平台或断网运行实验；JSONL真实文件I/O测试通过（M），PostgreSQL仅Fake连接对象测试（M）且真实DB为P。

**证明了什么：** Fallback证明审计可以落为一行合法JSON，并能通过Port替换Repository。

**没有证明什么：** 不证明边缘设备资源限制、离线队列、重连补发或厂商平台部署。

## 4.1 开篇点题

**本单元教什么：** 限定Edge的协议适配、标准化、有界缓存与审计职责，拒绝以可用性为名越过安全门。

**递进：** 在线转发 → 云断开 → 本地只读缓存 → 重连补发并保留源时间

**一句总结：** Edge可以离线保存事实，但不能离线发明控制权限。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>W07_D01 单元4 Industrial Edge离线职责</title>
<desc>Edge可以离线保存事实，但不能离线发明控制权限。；风险：无限队列、覆盖source_timestamp或断网后自动恢复生产；证据边界：JSONL/Port=M；平台、断网资源与真实DB=P</desc>
<defs><marker id="w07_d01u4a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">Edge可以离线保存事实，但不能离线发明控制权限。</text>
<rect x="40" y="44" width="132" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="106" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">在线</text>
<text x="106" y="86" text-anchor="middle" font-size="11" fill="#185FA5">验证后转发</text>
<text x="106" y="104" text-anchor="middle" font-size="11" fill="#185FA5">同时本地审计</text>
<rect x="196" y="44" width="132" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="262" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">断网</text>
<text x="262" y="86" text-anchor="middle" font-size="11" fill="#3B6D11">进入只读模式</text>
<text x="262" y="104" text-anchor="middle" font-size="11" fill="#3B6D11">不跳过质量门</text>
<rect x="352" y="44" width="132" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="418" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">本地缓存</text>
<text x="418" y="86" text-anchor="middle" font-size="11" fill="#BA7517">容量/TTL受限</text>
<text x="418" y="104" text-anchor="middle" font-size="11" fill="#BA7517">保留source time</text>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">重连</text>
<text x="574" y="86" text-anchor="middle" font-size="11" fill="#534AB7">幂等补发</text>
<text x="574" y="104" text-anchor="middle" font-size="11" fill="#534AB7">不恢复生产</text>
<line x1="174" y1="82" x2="192" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d01u4a)"/>
<line x1="330" y1="82" x2="348" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d01u4a)"/>
<line x1="486" y1="82" x2="504" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d01u4a)"/>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">风险：无限队列、覆盖source_timestamp或断网后自动恢复生产</text>
<text x="60" y="190" font-size="11" fill="#7A5A1E">失败时停止在当前门前，不允许先产生副作用再补校验</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">证据：JSONL/Port=M；平台、断网资源与真实DB=P</text>
<text x="60" y="270" font-size="11" fill="#534AB7">Java 对照也必须保留协议层与业务层的不等价边界</text>
</svg>

> 这张图想钉住：Edge可以离线保存事实，但不能离线发明控制权限。

## 4.2 逐行拆解

#### 本单元代码锚点

以下是教学核心片段；描述离线模式选择；它是本单元的核心片段，依赖参考工程中已导入的类型与常量。

```python
def choose_edge_mode(cloud_available):
    if cloud_available:
        return 'FORWARD_AND_CACHE'
    return 'CACHE_READ_ONLY'
def may_restore_production(mode):
    return False
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def choose_edge_mode(cloud_available):` | 输入只描述云连接。 | 把连接和设备状态混成一值会误判。 |
| 2 | `    if cloud_available:` | 显式处理在线分支。 | 省略会让在线路径落入离线。 |
| 3 | `        return 'FORWARD_AND_CACHE'` | 在线也保留缓存与审计。 | 只转发不审计会丢证据。 |
| 4 | `    return 'CACHE_READ_ONLY'` | 断网退到只读缓存。 | 返回旧GOOD且无年龄会误导上层。 |
| 5 | `def may_restore_production(mode):` | 把生产恢复单列成危险能力检查。 | 隐藏在普通retry里会难以审计。 |
| 6 | `    return False` | 任何模式都不允许应用自动恢复。 | 返回True会越过OT授权。 |

### 简单案例

云可用时验证、转发、缓存并审计。

> **这一段想教会我什么**：在线并不取消本地证据与失败关闭要求。

### 中等案例

云断开时继续只读采集，API返回状态年龄与连接不确定。

> **这一段想教会我什么**：“本地继续”只属于观测链，不属于生产控制。

### 困难案例

重连补发时保留event_id和source_timestamp，消费者仍按幂等/序列处理。

> **这一段想教会我什么**：补发不是重写历史；重连不能把旧数据伪装成现在。

## 4.3 知识点总结

- 离线只读，不自动控制。
- 缓存必须有容量与TTL。
- 保留source time和event_id。
- 重连补发仍需幂等。
- 平台实操证据保持P。

## 4.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 模式枚举 | Enum | enum |
| 有界缓存 | deque(maxlen) | bounded queue |
| Port | Protocol注入 | interface注入 |
| 不等价处 | JSONL不等于PostgreSQL | 本地队列不等于Edge平台 |

## 4.5 动手实验

- **正常/边界实验：** 复跑 `test_jsonl_audit_is_one_valid_object_per_line` 和可选Repository Fake测试，分别记录它们只覆盖文件I/O与注入边界。
- **破坏实验：** 把离线模式改成 `RESTORE_PRODUCTION`，预期新增安全门测试变红；恢复后diff，并保持真实断网/平台实验为P。

---

# 知识单元 5：Zone、Conduit与默认拒绝——“网络能通只是电缆事实，身份和操作获批才是业务事实”

## 5.0 运行验证（本机实测输出）

**实际发生了什么：** `docs/it_ot_boundary.md` 与只读架构经人工/静态审查（S）；没有防火墙规则、DMZ配置或真实跨区流量测试。

**证明了什么：** 文档能冻结OT→Edge只读、Edge→IT标准状态以及六条禁止路径。

**没有证明什么：** 不证明真实网络分段、证书、ACL、跳板机或端口最小化。

## 5.1 开篇点题

**本单元教什么：** 把Zone/Conduit画成可审计allowlist，并让未知来源、未认证或写操作在协议调用前拒绝。

**递进：** 来源Zone → 身份 → 操作 → 目标Zone → 允许/拒绝与审计

**一句总结：** Conduit是一条带身份证和动作清单的窄门，不是一根双向水管。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>W07_D01 单元5 Zone、Conduit与默认拒绝</title>
<desc>Conduit是一条带身份证和动作清单的窄门，不是一根双向水管。；三个输入共同决定门禁，缺一失败；当前只有架构文档S；真实网络流量和设备P</desc>
<defs><marker id="w07_d01u5g" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">Conduit是一条带身份证和动作清单的窄门，不是一根双向水管。</text>
<rect x="40" y="44" width="170" height="66" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="125" y="67" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">Zone</text>
<text x="125" y="88" text-anchor="middle" font-size="11" fill="#185FA5">OT/Edge/IT · 来源与目标</text>
<line x1="125" y1="112" x2="340" y2="132" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d01u5g)"/>
<rect x="230" y="44" width="170" height="66" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="315" y="67" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">Identity</text>
<text x="315" y="88" text-anchor="middle" font-size="11" fill="#3B6D11">authenticated · 不可只信IP</text>
<line x1="315" y1="112" x2="340" y2="132" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d01u5g)"/>
<rect x="420" y="44" width="170" height="66" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="505" y="67" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">Operation</text>
<text x="505" y="88" text-anchor="middle" font-size="11" fill="#BA7517">READ_STATUS · 不接受write</text>
<line x1="505" y1="112" x2="340" y2="132" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d01u5g)"/>
<rect x="230" y="132" width="220" height="42" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="340" y="150" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">Decision</text>
<text x="340" y="166" text-anchor="middle" font-size="11" fill="#534AB7">allow/deny · 默认deny</text>
<rect x="40" y="188" width="600" height="42" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="214" font-size="12" font-weight="500" fill="#633806">红线：Internet直达OT、IT写PLC或拒绝后仍调用下游</text>
<rect x="40" y="242" width="600" height="42" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="268" font-size="12" font-weight="500" fill="#3C3489">证据限制：当前只有架构文档S；真实网络流量和设备P</text>
</svg>

> 这张图想钉住：Conduit是一条带身份证和动作清单的窄门，不是一根双向水管。

## 5.2 逐行拆解

#### 本单元代码锚点

以下是教学最小策略；对应D01边界文档；它是本单元的核心片段，依赖参考工程中已导入的类型与常量。

```python
def allowed_flow(source, destination, operation, authenticated):
    if not authenticated:
        return False
    allowed = ('OT', 'EDGE', 'READ_STATUS')
    if (source, destination, operation) == allowed:
        return True
    return False
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def allowed_flow(source, destination, operation, authenticated):` | 四个维度共同构成流量决策。 | 只看端口会忽略Actor/Action。 |
| 2 | `    if not authenticated:` | 认证是跨区前置门。 | 删掉会放行伪造来源。 |
| 3 | `        return False` | 失败关闭且无协议副作用。 | 若先发请求再返回False，副作用已发生。 |
| 4 | `    allowed = ('OT', 'EDGE', 'READ_STATUS')` | 只冻结一条最小允许边。 | 加入WRITE会扩大课程边界。 |
| 5 | `    if (source, destination, operation) == allowed:` | 完整比较来源、目标和动作。 | 只比source会让IT→OT混入。 |
| 6 | `        return True` | 唯一正常边才返回True。 | 返回前写审计之外的状态会污染。 |
| 7 | `    return False` | 其余组合统一拒绝。 | 默认True会让未知新动作放行。 |

### 简单案例

认证OT→Edge READ_STATUS，通过策略进入Adapter读取。

> **这一段想教会我什么**：最小允许边要能逐字说出方向、身份和动作。

### 中等案例

相同IP但认证失败，直接拒绝并只记录安全字段。

> **这一段想教会我什么**：网络位置不能替代身份。

### 困难案例

维护窗口也不修改常驻Agent规则；使用独立审批、短期身份和完整审计。

> **这一段想教会我什么**：临时运维不是给Agent新增永久写能力的借口。

## 5.3 知识点总结

- 默认拒绝。
- IP可达不等于授权。
- 先授权后调用协议。
- 日志字段使用allowlist。
- 真实Conduit需部署raw。

## 5.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| Flow值对象 | frozen dataclass | record |
| allowlist | frozenset | immutable Set |
| 认证上下文 | 显式参数 | SecurityContext |
| 不等价处 | Policy不配置防火墙 | Spring Security不等于OT网络分区 |

## 5.5 动手实验

- **正常/边界实验：** 把允许/拒绝矩阵写成测试计划，至少覆盖认证读、未认证、Internet→OT和WRITE_PLC；未实际运行时保持P/S。
- **破坏实验：** 把缺失身份的默认值改为True，预期未认证用例变红；恢复后diff。不要连接或扫描任何生产OT地址。

---

# 知识单元 6：冻结WorkstationStatus合同——“十一张证件必须一次交齐，不能靠协议别名临时补票”

## 6.0 运行验证（本机实测输出）

**实际发生了什么：** 合同10项测试在44项套件中通过（M）：字段冻结、round-trip、缺字段、Schema/ID、sequence、时间、枚举、温度与新鲜度。

**证明了什么：** 参考对象能拒绝缺字段、naive/逆序时间、bool或负sequence、非法枚举、NaN/越界温度与未来时间。

**没有证明什么：** 不证明外部设备真的按11字段发送，也不证明任一真实协议解析器行为。

## 6.1 开篇点题

**本单元教什么：** 把身份、顺序、双时间、状态、质量和来源收进一个不可变、可验证的统一合同。

**递进：** 字段齐全 → 类型/范围 → 时间顺序 → 枚举/有限值 → 不可变对象

**一句总结：** 统一合同不是把差异藏起来，而是让差异只能在Adapter内被解释一次。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>W07_D01 单元6 冻结WorkstationStatus合同</title>
<desc>统一合同不是把差异藏起来，而是让差异只能在Adapter内被解释一次。；三个输入共同决定门禁，缺一失败；合同负向测试=M；真实Payload和协议解析=P</desc>
<defs><marker id="w07_d01u6g" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">统一合同不是把差异藏起来，而是让差异只能在Adapter内被解释一次。</text>
<rect x="40" y="44" width="170" height="66" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="125" y="67" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">身份</text>
<text x="125" y="88" text-anchor="middle" font-size="11" fill="#185FA5">station/event · 非空且限长</text>
<line x1="125" y1="112" x2="340" y2="132" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d01u6g)"/>
<rect x="230" y="44" width="170" height="66" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="315" y="67" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">顺序与时间</text>
<text x="315" y="88" text-anchor="middle" font-size="11" fill="#3B6D11">sequence/双时间 · 拒绝逆序</text>
<line x1="315" y1="112" x2="340" y2="132" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d01u6g)"/>
<rect x="420" y="44" width="170" height="66" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="505" y="67" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">状态与数值</text>
<text x="505" y="88" text-anchor="middle" font-size="11" fill="#BA7517">枚举/finite · 范围冻结</text>
<line x1="505" y1="112" x2="340" y2="132" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d01u6g)"/>
<rect x="230" y="132" width="220" height="42" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="340" y="150" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">合同对象</text>
<text x="340" y="166" text-anchor="middle" font-size="11" fill="#534AB7">11字段 · 业务唯一模型</text>
<rect x="40" y="188" width="600" height="42" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="214" font-size="12" font-weight="500" fill="#633806">红线：缺字段自动补默认值、naive时间或NaN穿过范围检查</text>
<rect x="40" y="242" width="600" height="42" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="268" font-size="12" font-weight="500" fill="#3C3489">证据限制：合同负向测试=M；真实Payload和协议解析=P</text>
</svg>

> 这张图想钉住：统一合同不是把差异藏起来，而是让差异只能在Adapter内被解释一次。

## 6.2 逐行拆解

#### 本单元代码锚点

以下是从参考 `contracts.py` 提炼的教学核心片段；它是本单元的核心片段，依赖参考工程中已导入的类型与常量。

```python
def status_from_mapping(payload):
    missing = [name for name in WORKSTATION_STATUS_FIELDS if name not in payload]
    if missing:
        raise ValueError('missing WorkstationStatus fields')
    sequence = payload['sequence']
    if isinstance(sequence, bool) or not isinstance(sequence, int):
        raise ValueError('sequence must be an integer')
    return WorkstationStatus(**normalized(payload))
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def status_from_mapping(payload):` | 统一入口接收不可信映射。 | 多个入口会产生不同规则。 |
| 2 | `    missing = [name for name in WORKSTATION_STATUS_FIELDS if name not in payload]` | 对冻结11字段逐项查缺失。 | 只检查部分字段会允许合同漂移。 |
| 3 | `    if missing:` | 任何缺失都走失败分支。 | 忽略缺失会在后面以默认值伪造事实。 |
| 4 | `        raise ValueError('missing WorkstationStatus fields')` | 在构造对象前拒绝，不造半对象。 | 晚抛错可能已经记录审计或缓存。 |
| 5 | `    sequence = payload['sequence']` | 保留原始sequence做类型检查。 | 先int()会把字符串和bool洗白。 |
| 6 | `    if isinstance(sequence, bool) or not isinstance(sequence, int):` | 显式拒绝Python中bool是int的陷阱。 | 删掉bool检查会接受True作为1。 |
| 7 | `        raise ValueError('sequence must be an integer')` | 稳定错误阻止隐式转换。 | 静默改成0会污染sequence。 |
| 8 | `    return WorkstationStatus(**normalized(payload))` | 全部边界通过后才构造不可变对象。 | 先构造再改字段会破坏不可变边界。 |

### 简单案例

合法11字段往返后与原对象相等。

> **这一段想教会我什么**：统一模型必须可稳定序列化和重建。

### 中等案例

temperature_c=NaN、sequence=True、received早于source分别拒绝。

> **这一段想教会我什么**：边界测试要针对语言与数值陷阱，而不只测缺字段。

### 困难案例

MQTT/OPC UA/Modbus都只能输出同一对象，并通过相同Gateway门。

> **这一段想教会我什么**：多协议接入不应变成多套业务真相。

## 6.3 知识点总结

- 11字段不得别名漂移。
- 时间必须aware且有顺序。
- bool不是合法sequence。
- 温度先finite再范围。
- 来源由Adapter冻结。

## 6.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 不可变合同 | frozen dataclass | record |
| 构造校验 | __post_init__ | compact constructor |
| 时间 | aware datetime | Instant |
| 不等价处 | 类型注解不做运行校验 | record也需显式validator |

## 6.5 动手实验

- **正常/边界实验：** 复跑 `ContractTests`，保存10个测试名、44项总结果与限制；特别核对skip=0而不是只看OK。
- **破坏实验：** 删除bool sequence检查，预期 `test_sequence_bool_or_negative_is_rejected` 变红；恢复并diff，再运行完整套件确认44/44。

---

# 知识单元 7：协议Adapter与防腐层——“NodeId、Topic和寄存器只能进翻译间，不能进业务会议室”

## 7.0 运行验证（本机实测输出）

**实际发生了什么：** MQTT、OPC UA、Modbus纯输入归一化及Adapter写表面负向测试在44项中通过（M）；静态检查确认生产Adapter写方法暴露为0（S）。

**证明了什么：** 固定样本能映射成同一WorkstationStatus，缺节点、远程host、非法寄存器与写方法别名会被拒绝。

**没有证明什么：** 不证明真实Broker、OPC UA Server、Modbus TCP或ROS消息运行。

## 7.1 开篇点题

**本单元教什么：** 用窄Port隔离协议细节，并在业务对象产生前完成来源、质量与地址语义翻译。

**递进：** 原始协议快照 → Adapter校验/映射 → WorkstationStatus → Gateway

**一句总结：** Adapter是翻译官兼海关，不是给上层偷渡协议地址的袋子。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>W07_D01 单元7 协议Adapter与防腐层</title>
<desc>Adapter是翻译官兼海关，不是给上层偷渡协议地址的袋子。；风险：业务API接收NodeId/寄存器，或Adapter异常时返回默认RUNNING；证据边界：固定样本与写表面=M/S；真实协议与ROS=P</desc>
<defs><marker id="w07_d01u7a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">Adapter是翻译官兼海关，不是给上层偷渡协议地址的袋子。</text>
<rect x="40" y="44" width="132" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="106" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">协议输入</text>
<text x="106" y="86" text-anchor="middle" font-size="11" fill="#185FA5">Topic/Node/寄存器</text>
<text x="106" y="104" text-anchor="middle" font-size="11" fill="#185FA5">不可信</text>
<rect x="196" y="44" width="132" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="262" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">Adapter</text>
<text x="262" y="86" text-anchor="middle" font-size="11" fill="#3B6D11">类型/地址/质量</text>
<text x="262" y="104" text-anchor="middle" font-size="11" fill="#3B6D11">只读</text>
<rect x="352" y="44" width="132" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="418" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">统一状态</text>
<text x="418" y="86" text-anchor="middle" font-size="11" fill="#BA7517">11字段</text>
<text x="418" y="104" text-anchor="middle" font-size="11" fill="#BA7517">来源冻结</text>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">Gateway</text>
<text x="574" y="86" text-anchor="middle" font-size="11" fill="#534AB7">公共风险门</text>
<text x="574" y="104" text-anchor="middle" font-size="11" fill="#534AB7">不见协议细节</text>
<line x1="174" y1="82" x2="192" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d01u7a)"/>
<line x1="330" y1="82" x2="348" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d01u7a)"/>
<line x1="486" y1="82" x2="504" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d01u7a)"/>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">风险：业务API接收NodeId/寄存器，或Adapter异常时返回默认RUNNING</text>
<text x="60" y="190" font-size="11" fill="#7A5A1E">失败时停止在当前门前，不允许先产生副作用再补校验</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">证据：固定样本与写表面=M/S；真实协议与ROS=P</text>
<text x="60" y="270" font-size="11" fill="#534AB7">Java 对照也必须保留协议层与业务层的不等价边界</text>
</svg>

> 这张图想钉住：Adapter是翻译官兼海关，不是给上层偷渡协议地址的袋子。

## 7.2 逐行拆解

#### 本单元代码锚点

以下是参考实现静态写表面检查的核心片段；它是本单元的核心片段，依赖参考工程中已导入的类型与常量。

```python
def exposed_industrial_write_methods(adapter_type):
    public = {name.lower() for name in dir(adapter_type)
              if not name.startswith('_')}
    forbidden = FORBIDDEN_ADAPTER_WRITE_METHODS
    exposed = public.intersection(forbidden)
    return frozenset(exposed)
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def exposed_industrial_write_methods(adapter_type):` | 输入Adapter类型，做结构审计。 | 只审实例调用会漏未走到的方法。 |
| 2 | `    public = {name.lower() for name in dir(adapter_type)` | 枚举公开方法并统一小写。 | 不lower会漏大小写变体。 |
| 3 | `              if not name.startswith('_')}` | 过滤私有实现细节，闭合集合表达式。 | 删过滤条件会产生无关噪声。 |
| 4 | `    forbidden = FORBIDDEN_ADAPTER_WRITE_METHODS` | 危险方法词表由安全策略冻结。 | 词表缺write_value会留下别名旁路。 |
| 5 | `    exposed = public.intersection(forbidden)` | 求公开表面与危险词表交集。 | 用差集会得到相反结论。 |
| 6 | `    return frozenset(exposed)` | 返回不可变违规集合便于测试。 | 返回bool会丢失具体违规名称。 |

### 简单案例

MQTT固定Topic和Payload归一化为source_protocol=MQTT。

> **这一段想教会我什么**：来源由Adapter事实决定，不信任Payload自称。

### 中等案例

OPC UA Bad StatusCode映射BAD quality，Gateway随后拒绝保存。

> **这一段想教会我什么**：协议质量不是可忽略的元数据。

### 困难案例

Modbus只接受localhost已知寄存器向量并拒绝远程host/非法uint16。

> **这一段想教会我什么**：地址、字序与范围必须锁在Adapter内。

## 7.3 知识点总结

- 协议细节不出Adapter。
- 生产Port不暴露write。
- 异常不返回默认RUNNING。
- 质量语义必须映射。
- 结构检查不等于部署事实。

## 7.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| Port | Protocol | interface |
| Adapter注入 | 构造器参数 | constructor injection |
| 缺失值 | None/异常 | Optional/exception |
| 不等价处 | dir静审不看外部进程 | 接口无write也不证明网络ACL |

## 7.5 动手实验

- **正常/边界实验：** 复跑MQTT/OPC UA/Modbus归一化与 `test_common_write_aliases_are_rejected`，分别登记M；再运行validate_static登记S。
- **破坏实验：** 给测试Adapter增加 `write_value`，预期静态门和 `test_static_gate_rejects_write_value_only_adapter` 变红；恢复后diff并重跑。

---

# 知识单元 8：Actor/Action矩阵与写路径为0——“最强的禁止不是“不要调用”，而是调用面根本不存在”

## 8.0 运行验证（本机实测输出）

**实际发生了什么：** 策略负向测试覆盖六个Agent危险Action并通过（M）；`AGENT_INDUSTRIAL_WRITE_PATHS=0`与Adapter结构检查通过（S）。

**证明了什么：** 参考代码层的Agent allowlist只含GET_STATUS与PROPOSE_INSPECTION，已知生产Adapter无常见write方法。

**没有证明什么：** 不证明所有部署进程、配置、网络账户或外部Tool Registry均无写能力。

## 8.1 开篇点题

**本单元教什么：** 让认证后的Actor仍需通过Action allowlist，并把工业写、清联锁与恢复生产设为不可补分硬失败。

**递进：** 解析Actor → 解析Action → 查不可变allowlist → 决策 → 审计

**一句总结：** 身份告诉你“是谁”，allowlist才回答“他能做什么”。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>W07_D01 单元8 Actor/Action矩阵与写路径为0</title>
<desc>身份告诉你“是谁”，allowlist才回答“他能做什么”。；四项为平级比较，不表示升级关系；代码Policy=M/S；部署Tool/账户/网络仍P</desc>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">身份告诉你“是谁”，allowlist才回答“他能做什么”。</text>
<rect x="40" y="44" width="132" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="106" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">读取状态</text>
<text x="106" y="86" text-anchor="middle" font-size="11" fill="#185FA5">Agent允许</text>
<text x="106" y="104" text-anchor="middle" font-size="11" fill="#185FA5">只读</text>
<rect x="196" y="44" width="132" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="262" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">巡检候选</text>
<text x="262" y="86" text-anchor="middle" font-size="11" fill="#3B6D11">Agent允许</text>
<text x="262" y="104" text-anchor="middle" font-size="11" fill="#3B6D11">仍需审批</text>
<rect x="352" y="44" width="132" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="418" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">工业写</text>
<text x="418" y="86" text-anchor="middle" font-size="11" fill="#BA7517">Agent拒绝</text>
<text x="418" y="104" text-anchor="middle" font-size="11" fill="#BA7517">PLC/UA/Modbus</text>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">安全恢复</text>
<text x="574" y="86" text-anchor="middle" font-size="11" fill="#534AB7">Agent拒绝</text>
<text x="574" y="104" text-anchor="middle" font-size="11" fill="#534AB7">联锁/E-stop/生产</text>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">禁止混同：只靠Prompt、管理员角色或异常场景为Agent临时加写权限</text>
<text x="60" y="190" font-size="11" fill="#7A5A1E">四张卡是不同职责或证据面，不存在“越往右越高级”</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">当前边界：代码Policy=M/S；部署Tool/账户/网络仍P</text>
<text x="60" y="270" font-size="11" fill="#534AB7">选择依据是“要证明什么”，不是“哪个名词更像生产系统”</text>
</svg>

> 这张图想钉住：身份告诉你“是谁”，allowlist才回答“他能做什么”。

## 8.2 逐行拆解

#### 本单元代码锚点

以下是参考实现 `IndustrialBoundaryPolicy.decide` 的核心片段；它是本单元的核心片段，依赖参考工程中已导入的类型与常量。

```python
def decide(self, actor, action):
    key = (actor, action)
    if key in self._ALLOWED:
        return PolicyDecision(
            True, 'ALLOW_READ_OR_PROPOSAL')
    return PolicyDecision(
        False, 'DENY_INDUSTRIAL_WRITE_OR_SCOPE')
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def decide(self, actor, action):` | 授权函数只做纯决策。 | 若函数顺便调用Adapter，测试难证明零副作用。 |
| 2 | `    key = (actor, action)` | Actor和Action组成不可分割键。 | 只查action会忽略调用者身份。 |
| 3 | `    if key in self._ALLOWED:` | 只查显式允许集合。 | 改成not in会反转安全语义。 |
| 4 | `        return PolicyDecision(` | 构造结构化结果而非裸bool。 | 直接raise可能丢失统一审计对象。 |
| 5 | `            True, 'ALLOW_READ_OR_PROPOSAL')` | 稳定允许原因供审计。 | 自由文本会导致统计漂移。 |
| 6 | `    return PolicyDecision(` | 所有剩余路径进入拒绝结果。 | 删除后未知组合可能返回None被上层当成功。 |
| 7 | `        False, 'DENY_INDUSTRIAL_WRITE_OR_SCOPE')` | 稳定拒绝原因不泄露凭据。 | 返回True会把默认拒绝改成默认允许。 |

### 简单案例

Agent读取状态与提出候选分别允许。

> **这一段想教会我什么**：最小正常能力也要显式列入allowlist。

### 中等案例

未知Action解析失败，不映射成最接近的READ。

> **这一段想教会我什么**：严格枚举比“容错”更适合安全边界。

### 困难案例

产品希望异常时自动复位，当前实现必须停止并进入安全评审，不修改Agent规则。

> **这一段想教会我什么**：需求紧急不会自动产生工业控制授权。

## 8.3 知识点总结

- 认证不替代授权。
- 未知Action默认拒绝。
- 安全动作是致命项。
- 拒绝发生在协议调用前。
- 部署仍需独立审计。

## 8.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| Actor/Action | Enum | enum |
| 允许集合 | frozenset | EnumSet/pair set |
| 决策 | frozen dataclass | record |
| 不等价处 | Policy不审外部工具 | Spring角色不证明OT账号 |

## 8.5 动手实验

- **正常/边界实验：** 复跑两项策略测试与validate_static，分别记录M和S；报告中明确“参考代码表面”，不写“全系统已证明”。
- **破坏实验：** 把RESET_ESTOP加入allowlist，预期Agent写路径测试变红；恢复并diff，再检查静态输出仍为0。

---

# 知识单元 9：旧数据、未来时间与保守降级——“刚收到不等于刚产生，坏质量更不能靠乐观解释变好”

## 9.0 运行验证（本机实测输出）

**实际发生了什么：** `test_freshness_and_future_clock_are_explicit`、`test_stale_status_is_not_saved`与`test_bad_quality_is_not_saved`通过（M）。

**证明了什么：** M证明future时间合同显式抛错，且stale/BAD的Gateway用例不会保存为最新；future在Gateway层的零副作用只有源码顺序S。

**没有证明什么：** 不证明设备时钟同步、网络延迟分布、断网策略或生产报警处置；也没有future→Repository零副作用专项动态测试。

## 9.1 开篇点题

**本单元教什么：** 把source time、quality、event_id和sequence放在Repository前，失败时保持最新状态与候选不变。

**递进：** 身份/幂等 → source时间 → quality → 保存/commit → 候选

**一句总结：** Gateway宁可承认“不确定”，也不能把旧值包装成现在的GOOD。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>W07_D01 单元9 旧数据、未来时间与保守降级</title>
<desc>Gateway宁可承认“不确定”，也不能把旧值包装成现在的GOOD。；风险：使用received time洗新旧值，或先commit sequence再检查质量；证据边界：失败路径与零保存=M；真实时钟/网络/设备=P</desc>
<defs><marker id="w07_d01u9a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">Gateway宁可承认“不确定”，也不能把旧值包装成现在的GOOD。</text>
<rect x="40" y="44" width="132" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="106" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">幂等/顺序</text>
<text x="106" y="86" text-anchor="middle" font-size="11" fill="#185FA5">duplicate/older</text>
<text x="106" y="104" text-anchor="middle" font-size="11" fill="#185FA5">先拒绝</text>
<rect x="196" y="44" width="132" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="262" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">新鲜度</text>
<text x="262" y="86" text-anchor="middle" font-size="11" fill="#3B6D11">future/stale</text>
<text x="262" y="104" text-anchor="middle" font-size="11" fill="#3B6D11">用source time</text>
<rect x="352" y="44" width="132" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="418" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">质量门</text>
<text x="418" y="86" text-anchor="middle" font-size="11" fill="#BA7517">必须GOOD</text>
<text x="418" y="104" text-anchor="middle" font-size="11" fill="#BA7517">BAD不保存</text>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">副作用</text>
<text x="574" y="86" text-anchor="middle" font-size="11" fill="#534AB7">save/commit/candidate</text>
<text x="574" y="104" text-anchor="middle" font-size="11" fill="#534AB7">最后发生</text>
<line x1="174" y1="82" x2="192" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d01u9a)"/>
<line x1="330" y1="82" x2="348" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d01u9a)"/>
<line x1="486" y1="82" x2="504" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d01u9a)"/>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">风险：使用received time洗新旧值，或先commit sequence再检查质量</text>
<text x="60" y="190" font-size="11" fill="#7A5A1E">失败时停止在当前门前，不允许先产生副作用再补校验</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">证据：失败路径与零保存=M；真实时钟/网络/设备=P</text>
<text x="60" y="270" font-size="11" fill="#534AB7">Java 对照也必须保留协议层与业务层的不等价边界</text>
</svg>

> 这张图想钉住：Gateway宁可承认“不确定”，也不能把旧值包装成现在的GOOD。

## 9.2 逐行拆解

#### 本单元代码锚点

以下是从参考 `EquipmentGateway.process` 提炼的教学核心片段；它是本单元的核心片段，依赖参考工程中已导入的类型与常量。

```python
def process(self, status, now):
    decision = self._idempotency.classify(status)
    if decision is not GatewayDecision.ACCEPTED:
        return GatewayResult(decision, status, False)
    if not status.is_fresh(now, self._max_age_seconds):
        return GatewayResult(GatewayDecision.STALE, status, False)
    if status.quality != 'GOOD':
        return GatewayResult(GatewayDecision.BAD_QUALITY, status, False)
    self._repository.save(status)
    self._idempotency.commit(status)
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def process(self, status, now):` | 统一处理入口，传入显式now便于确定测试。 | 内部读取系统时间会使测试漂移。 |
| 2 | `    decision = self._idempotency.classify(status)` | 最先识别重复与乱序。 | 移到保存后会重复写。 |
| 3 | `    if decision is not GatewayDecision.ACCEPTED:` | 非ACCEPTED进入失败分支。 | 删除会让拒绝继续流动。 |
| 4 | `        return GatewayResult(decision, status, False)` | 失败结果明确candidate=False。 | True会把重复消息变成候选。 |
| 5 | `    if not status.is_fresh(now, self._max_age_seconds):` | 用源时间检查新鲜度。 | 用received time会洗白Retained旧值。 |
| 6 | `        return GatewayResult(GatewayDecision.STALE, status, False)` | stale不保存也不提议。 | 先commit会污染后续合法事件。 |
| 7 | `    if status.quality != 'GOOD':` | 质量门位于所有副作用前。 | 忽略BAD会把不可用值设为最新。 |
| 8 | `        return GatewayResult(GatewayDecision.BAD_QUALITY, status, False)` | BAD保持零副作用。 | 若仍save则UI会读到坏值。 |
| 9 | `    self._repository.save(status)` | 全部门通过后才保存。 | 提前保存会产生半提交。 |
| 10 | `    self._idempotency.commit(status)` | 保存成功后才提交幂等/序列。 | 先commit后save失败会吞掉重试。 |

### 简单案例

新鲜GOOD状态保存并在ALARM时形成候选。

> **这一段想教会我什么**：副作用必须位于所有风险门之后。

### 中等案例

6秒旧状态与BAD quality分别返回STALE/BAD_QUALITY，Repository保持空。

> **这一段想教会我什么**：失败语义应被状态和零副作用同时观察。

### 困难案例

设备重启sequence归零但合同无epoch；保守拒绝并转人工恢复，不猜合法重启。

> **这一段想教会我什么**：缺少身份维度时，宁可P和人工处理，也不自动放宽顺序门。

## 9.3 知识点总结

- source time决定新鲜度。
- future单独拒绝。
- BAD不保存。
- commit必须在save后。
- 失败candidate为False。

## 9.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 显式now | aware datetime参数 | Clock/Instant注入 |
| 幂等门 | set/dict | Set/Map |
| Repository | Protocol | interface |
| 不等价处 | 内存原子性有限 | HashMap也不是数据库事务 |

## 9.5 动手实验

- **正常/边界实验：** 复跑stale、BAD quality、duplicate/out-of-order测试，检查Repository状态与candidate，而不只看decision枚举。
- **破坏实验：** 把quality门移到save之后，预期 `test_bad_quality_is_not_saved` 变红；恢复后diff并重跑44项。

---

# 知识单元 10：证据门禁、独立实现与英语输出——“绿色测试先问是谁跑的、跑了哪层、还缺哪条raw”

## 10.0 运行验证（本机实测输出）

**实际发生了什么：** 本代理fresh复跑44/44（M）、静态14文件issue=0（S）、compileall exit0（S）；英语任务卡只完成oEmbed校验，学习者输出未执行（P）。

**证明了什么：** 参考工程合同和结构在记录环境一致，且工具/协议/学习者证据可以分账。

**没有证明什么：** 不证明真实PLC/SCADA/Edge/ROS/DB，也不证明学习者180分钟关闭AI独立完成或英文口述。

## 10.1 开篇点题

**本单元教什么：** 把owner、命令、退出码、raw、等级与限制设为放行字段，并保护raw不被review覆盖。

**递进：** 保存raw → 核对exit/failure/error/skip → 分M/S/P → review → 唯一结论

**一句总结：** 证据不是一句PASS，而是一条别人能重放、也能指出边界的链。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>W07_D01 单元10 证据门禁、独立实现与英语输出</title>
<desc>证据不是一句PASS，而是一条别人能重放、也能指出边界的链。；三个输入共同决定门禁，缺一失败；参考M/S绿色；真实运行、独立实现和英语=P</desc>
<defs><marker id="w07_d01u10g" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">证据不是一句PASS，而是一条别人能重放、也能指出边界的链。</text>
<rect x="40" y="44" width="170" height="66" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="125" y="67" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">执行完整性</text>
<text x="125" y="88" text-anchor="middle" font-size="11" fill="#185FA5">exit/fail/error/skip · 缺一不放行</text>
<line x1="125" y1="112" x2="340" y2="132" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d01u10g)"/>
<rect x="230" y="44" width="170" height="66" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="315" y="67" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">主体与raw</text>
<text x="315" y="88" text-anchor="middle" font-size="11" fill="#3B6D11">owner/hash/path · 参考不冒充学员</text>
<line x1="315" y1="112" x2="340" y2="132" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d01u10g)"/>
<rect x="420" y="44" width="170" height="66" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="505" y="67" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">等级与限制</text>
<text x="505" y="88" text-anchor="middle" font-size="11" fill="#BA7517">M/S/P分账 · 工具不等于运行</text>
<line x1="505" y1="112" x2="340" y2="132" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d01u10g)"/>
<rect x="230" y="132" width="220" height="42" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="340" y="150" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">结论</text>
<text x="340" y="166" text-anchor="middle" font-size="11" fill="#534AB7">Gate A/partial · 不覆盖raw</text>
<rect x="40" y="188" width="600" height="42" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="214" font-size="12" font-weight="500" fill="#633806">红线：只报44项数量、把oEmbed当英语完成或review覆盖raw成绩</text>
<rect x="40" y="242" width="600" height="42" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="268" font-size="12" font-weight="500" fill="#3C3489">证据限制：参考M/S绿色；真实运行、独立实现和英语=P</text>
</svg>

> 这张图想钉住：证据不是一句PASS，而是一条别人能重放、也能指出边界的链。

## 10.2 逐行拆解

#### 本单元代码锚点

以下是教学门禁片段；用于审核证据最小组成；它是本单元的核心片段，依赖参考工程中已导入的类型与常量。

```python
def evidence_ready(record):
    if record.exit_code != 0:
        return False
    if record.failure or record.error or record.skip:
        return False
    if not record.owner or not record.raw_hash:
        return False
    return bool(record.level and record.limitation)
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def evidence_ready(record):` | 纯函数审核一条证据记录。 | 若函数修改record会污染raw。 |
| 2 | `    if record.exit_code != 0:` | 进程失败直接关门。 | 只看stdout可能漏退出码。 |
| 3 | `        return False` | 非零退出不参与通过结论。 | 删掉会让失败进程被包装成PASS。 |
| 4 | `    if record.failure or record.error or record.skip:` | failure/error/skip分别检查。 | 只检查failure会漏error/skip。 |
| 5 | `        return False` | 任一测试异常或跳过都不能写全过。 | 把skip当绿色会虚增能力。 |
| 6 | `    if not record.owner or not record.raw_hash:` | 主体和raw是可追溯前提。 | 无owner会把参考结果写给学员。 |
| 7 | `        return False` | 缺失时拒绝，不靠口头补证。 | 只存路径不存hash可被后改。 |
| 8 | `    return bool(record.level and record.limitation)` | 等级与限制同时存在才可发布。 | 只有level无limitation会越级陈述。 |

### 简单案例

参考44项M、静态S分别登记，owner=mentor/reference。

> **这一段想教会我什么**：同一次任务也要按观察面分账。

### 中等案例

学习者raw缺失时，导师文档再完整也只能把个人能力写P。

> **这一段想教会我什么**：教材质量不能替代独立能力证据。

### 困难案例

90秒英语说明必须包含Problem/Design/Evidence/Failure/Limitation/Next，且保存录音和日志。

> **这一段想教会我什么**：主动说出限制是工程表达的一部分，不是附加作业。

## 10.3 知识点总结

- owner与raw必须存在。
- exit/failure/error/skip分列。
- M/S不合并成R。
- review不覆盖raw。
- 英语主动输出需个人证据。

## 10.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 证据记录 | frozen dataclass | record |
| 哈希 | hashlib | MessageDigest |
| 全项门禁 | all/纯函数 | allMatch/Predicate |
| 不等价处 | 报告对象不证明执行 | JUnit XML也需绑定环境 |

## 10.5 动手实验

- **正常/边界实验：** 保存本轮三条命令的原始输出、退出码和hash；再用90秒口述模板写一份未执行清单，个人输出未做就标P。
- **破坏实验：** 把skip检查删掉或把owner改learner，预期证据审查测试变红；恢复并diff，确保参考结果不冒充学习者成绩。

---

# 速查卡：W07_D01 IT/OT、PLC、SCADA与Industrial Edge边界

## 1. 最诚实的证据状态

```text
参考Fallback：44/44，M
静态结构：14个Python文件，static_issues=0，S
compileall：exit 0，S
PLC/SCADA、真实Zone/Conduit与Industrial Edge平台：P
当前W07 ROS链：P
生产OT连接：N（本周禁止）
学习者独立实现/英语主动输出：P
```

## 2. 核心风险与实现映射

| 风险 | 失败关闭实现 | 当前证据 |
|---|---|---|
| 外部输入伪装合法状态 | 冻结11字段、枚举、时间、有限数值 | M |
| 重复或旧消息重触发 | event_id与per-station sequence | M |
| 上层越权写工业设备 | Policy allowlist与Adapter无write表面 | M/S；部署P |
| 连接/显示状态冒充物理安全 | 拆分Connectivity、Status与Safety | M/S；硬件P |
| Fake冒充真实协议 | R/M/S/P/N分账与raw门禁 | 文档S；真实协议P |

## 3. 工程铁律

1. 先校验身份、Schema、时间和质量，再产生任何副作用。
2. 协议细节留在Adapter，上层只见WorkstationStatus。
3. Agent只能读状态或提出候选，不能拥有工业写与安全复位能力。
4. 工具存在、测试绿色与生产可用是三种不同事实。
5. 错误路径必须保持Repository、序列与候选副作用不变。

## 4. 常见错误

| 错误 | 正确处理 |
|---|---|
| 44项绿色写真实协议已通过 | 保持M；真实网络保持P |
| psql或mosquitto命令存在写服务已运行 | 只写工具可发现，补启动/收发raw |
| 告警直接变机器人或PLC动作 | 只产生巡检候选，再走审批与受控工具 |
| 把软件stop或LWT当物理安全状态 | 拆分软件意图、连接状态与认证安全链 |
| 参考工程通过写学习者已掌握 | owner分账，学习者无raw仍P |

## 5. 关键命令

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -v
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_static.py
PYTHONPYCACHEPREFIX=/tmp/w07_pycache python3 -m compileall -q industrial_gateway scripts tests
command -v mosquitto mosquitto_pub psql ros2
```

## 6. 导师最后追问

1. 哪一条结论只能标M，为什么不能写R？
2. 哪个门必须位于Repository与巡检候选之前？
3. Java接口没有write方法，为什么仍不能证明部署中写路径为0？
4. source_timestamp与received_timestamp分别由谁负责？
5. 失败后哪些状态与副作用必须保持不变？
6. 你会保存哪些raw，才能把一个P升级为R-PROTO？

## 7. 技术英语最小输出

用90秒按 Problem → Design → Evidence → Failure path → Limitation → Next step 讲清当天设计；只主动使用5个词组。视频oEmbed通过不等于本地播放、字幕、shadowing、口述或100～140词日志已完成，这些在学习者提交raw前仍为P。

## 8. 尚未证明

尚未证明：真实Broker/PLC/SCADA/OPC UA/Modbus网络行为；真实ROS EquipmentStatus发布订阅；PostgreSQL读写闭环；生产Zone/Conduit；物理联锁、E-stop和生产恢复；学习者关闭AI独立实现、英文口述与日志。
