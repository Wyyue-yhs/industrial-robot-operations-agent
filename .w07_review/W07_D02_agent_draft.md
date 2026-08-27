# W07_D02 导师逐单元指导版（Java 工程师迁移工业协议 · 大白话 + 证据审计）

> **配套文档**：W07_D02_MQTT_Topic、QoS、Retained与Last_Will、当日三向迁移详细教程、W07终审报告、标准库Fallback参考工程与英语任务卡。  
> **指导方式**：先按 R/M/S/P/N 对账，再从风险倒推职责；所有代码锚点逐行解释，所有失败先于副作用。  
> **学员画像**：有 Java/Python 工程经验，正在迁移 C++17、Ubuntu、ROS 2 与工业数据边界。  
> **硬性规则**：Agent只读状态或提出巡检候选；工业写、清联锁、复位物理E-stop、自动恢复生产与直接发布/cmd_vel的能力均为0。  
> **今日主题**：MQTT Topic、QoS、Retained与Last Will。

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


# 知识单元 1：Broker、Publisher、Subscriber与业务边界——“Broker只负责送件，不替你检查包裹内容和副作用”

## 1.0 运行验证（本机实测输出）

**实际发生了什么：** `MqttStatusAdapter`归一化测试通过（M）；`mosquitto`工具可发现但本轮没有启动Broker、TCP连接或pub/sub往返，真实MQTT为P。

**证明了什么：** 固定字符串输入可以进入Adapter并产出MqttEnvelope。

**没有证明什么：** 不证明Broker路由、认证、网络重发、并发回调或Session。

## 1.1 开篇点题

**本单元教什么：** 区分传输到达、解析通过、业务接受与副作用完成四层事实。

**递进：** Publisher → Broker路由 → Subscriber回调 → 业务风险门 → 副作用

**一句总结：** “消息到了”只到门口；是否入库、提议或拒绝还要过业务海关。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>W07_D02 单元1 Broker、Publisher、Subscriber与业务边界</title>
<desc>“消息到了”只到门口；是否入库、提议或拒绝还要过业务海关。；风险：把publish返回或回调到达写成“业务恰好一次成功”；证据边界：Adapter固定输入=M；真实Broker/TCP/回调线程=P</desc>
<defs><marker id="w07_d02u1a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">“消息到了”只到门口；是否入库、提议或拒绝还要过业务海关。</text>
<rect x="40" y="44" width="132" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="106" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">Publisher</text>
<text x="106" y="86" text-anchor="middle" font-size="11" fill="#185FA5">发布Topic/Payload</text>
<text x="106" y="104" text-anchor="middle" font-size="11" fill="#185FA5">不决定业务成功</text>
<rect x="196" y="44" width="132" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="262" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">Broker</text>
<text x="262" y="86" text-anchor="middle" font-size="11" fill="#3B6D11">按Topic路由</text>
<text x="262" y="104" text-anchor="middle" font-size="11" fill="#3B6D11">不验证11字段</text>
<rect x="352" y="44" width="132" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="418" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">Subscriber</text>
<text x="418" y="86" text-anchor="middle" font-size="11" fill="#BA7517">收到回调</text>
<text x="418" y="104" text-anchor="middle" font-size="11" fill="#BA7517">可能重复</text>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">Gateway</text>
<text x="574" y="86" text-anchor="middle" font-size="11" fill="#534AB7">合同/时间/幂等</text>
<text x="574" y="104" text-anchor="middle" font-size="11" fill="#534AB7">最后才保存</text>
<line x1="174" y1="82" x2="192" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u1a)"/>
<line x1="330" y1="82" x2="348" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u1a)"/>
<line x1="486" y1="82" x2="504" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u1a)"/>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">风险：把publish返回或回调到达写成“业务恰好一次成功”</text>
<text x="60" y="190" font-size="11" fill="#7A5A1E">失败时停止在当前门前，不允许先产生副作用再补校验</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">证据：Adapter固定输入=M；真实Broker/TCP/回调线程=P</text>
<text x="60" y="270" font-size="11" fill="#534AB7">Java 对照也必须保留协议层与业务层的不等价边界</text>
</svg>

> 这张图想钉住：“消息到了”只到门口；是否入库、提议或拒绝还要过业务海关。

## 1.2 逐行拆解

#### 本单元代码锚点

以下是教学Fallback总线；明确不是真实MQTT Broker；它是本单元的核心片段，依赖参考工程中已导入的类型与常量。

```python
class InMemoryBusFallback:
    def __init__(self):
        self._handlers = []
    def subscribe(self, handler):
        self._handlers.append(handler)
    def publish(self, topic, payload):
        for handler in tuple(self._handlers):
            handler(topic, payload)
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `class InMemoryBusFallback:` | 类名主动暴露Fallback性质。 | 命名成MqttBroker会误导证据。 |
| 2 | `    def __init__(self):` | 创建独立订阅集合。 | 隐式全局集合会串测试。 |
| 3 | `        self._handlers = []` | 列表只模拟本进程回调。 | 加入Socket却无真实协议会更难陈述。 |
| 4 | `    def subscribe(self, handler):` | 订阅显式注册处理器。 | 自动执行业务会耦合边界。 |
| 5 | `        self._handlers.append(handler)` | 保存回调，不建立网络连接。 | 允许回调修改列表会使顺序不稳定。 |
| 6 | `    def publish(self, topic, payload):` | 发布只接收Topic和Payload。 | 返回True不能代表业务成功。 |
| 7 | `        for handler in tuple(self._handlers):` | 复制快照避免迭代时列表变化。 | 直接迭代可因动态订阅漏/重复。 |
| 8 | `            handler(topic, payload)` | 逐个调用；业务仍需自行验证。 | 异常被吞掉会伪造接受。 |

### 简单案例

发布一条状态，两个订阅者各收到一次并独立校验。

> **这一段想教会我什么**：发布/订阅解耦不等于共享信任。

### 中等案例

一个回调抛错，Fallback测试应明确停止、隔离或汇总策略。

> **这一段想教会我什么**：错误传播是合同，不能靠线程偶然行为。

### 困难案例

保存后ACK前崩溃导致重投，业务以event_id/sequence保持副作用一次。

> **这一段想教会我什么**：传输确认与业务事务不在同一边界。

## 1.3 知识点总结

- Broker不验证业务Schema。
- 回调到达不等于保存。
- 异常传播要显式。
- 重复由业务幂等处理。
- Fallback保持M。

## 1.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 回调 | callable | functional interface |
| 订阅集合 | list | List |
| 消息对象 | frozen dataclass | record |
| 不等价处 | 方法调用无TCP/QoS | ApplicationEvent也不是MQTT |

## 1.5 动手实验

- **正常/边界实验：** 复跑 `test_qos1_status_normalizes` 并记录它只覆盖Adapter固定输入；不要启动公网或生产Broker。
- **破坏实验：** 让Fallback在处理器异常时仍返回“全部成功”，设计测试应变红；恢复明确错误策略并diff。真实Broker仍P。

---

# 知识单元 2：唯一Topic模板与station身份一致——“Topic是门牌，Payload是证件；两个工作站名字必须相同”

## 2.0 运行验证（本机实测输出）

**实际发生了什么：** Topic模板冻结、错误Topic和Topic/Payload station冲突测试通过（M）。

**证明了什么：** 纯Adapter能完整匹配唯一模板并拒绝错路由或身份冲突。

**没有证明什么：** 不证明真实Broker订阅过滤器、ACL或Topic在网络上实际出现。

## 2.1 开篇点题

**本单元教什么：** 严格解析 `factory/v1/workstations/{station_id}/status`，拒绝前缀匹配、通配符发布和多余层级。

**递进：** 完整匹配 → 提取station → 解析Payload → 对比身份 → 再规范化

**一句总结：** 门牌和证件对不上时，不能猜哪个是真的。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>W07_D02 单元2 唯一Topic模板与station身份一致</title>
<desc>门牌和证件对不上时，不能猜哪个是真的。；风险：只做starts-with、允许额外/write层或把Topic ID静默覆盖Payload；证据边界：Topic负向测试=M；Broker ACL与网络Topic=P</desc>
<defs><marker id="w07_d02u2a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">门牌和证件对不上时，不能猜哪个是真的。</text>
<rect x="40" y="44" width="132" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="106" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">完整Topic</text>
<text x="106" y="86" text-anchor="middle" font-size="11" fill="#185FA5">factory/v1/...</text>
<text x="106" y="104" text-anchor="middle" font-size="11" fill="#185FA5">五层固定</text>
<rect x="196" y="44" width="132" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="262" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">提取ID</text>
<text x="262" y="86" text-anchor="middle" font-size="11" fill="#3B6D11">ASCII allowlist</text>
<text x="262" y="104" text-anchor="middle" font-size="11" fill="#3B6D11">长度≤64</text>
<rect x="352" y="44" width="132" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="418" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">Payload ID</text>
<text x="418" y="86" text-anchor="middle" font-size="11" fill="#BA7517">station_id字段</text>
<text x="418" y="104" text-anchor="middle" font-size="11" fill="#BA7517">不得别名</text>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">一致性门</text>
<text x="574" y="86" text-anchor="middle" font-size="11" fill="#534AB7">相等才通过</text>
<text x="574" y="104" text-anchor="middle" font-size="11" fill="#534AB7">冲突拒绝</text>
<line x1="174" y1="82" x2="192" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u2a)"/>
<line x1="330" y1="82" x2="348" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u2a)"/>
<line x1="486" y1="82" x2="504" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u2a)"/>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">风险：只做starts-with、允许额外/write层或把Topic ID静默覆盖Payload</text>
<text x="60" y="190" font-size="11" fill="#7A5A1E">失败时停止在当前门前，不允许先产生副作用再补校验</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">证据：Topic负向测试=M；Broker ACL与网络Topic=P</text>
<text x="60" y="270" font-size="11" fill="#534AB7">Java 对照也必须保留协议层与业务层的不等价边界</text>
</svg>

> 这张图想钉住：门牌和证件对不上时，不能猜哪个是真的。

## 2.2 逐行拆解

#### 本单元代码锚点

以下是参考实现 `MqttStatusAdapter.normalize` 的Topic入口；它是本单元的核心片段，依赖参考工程中已导入的类型与常量。

```python
match = _MQTT_TOPIC.fullmatch(topic)
if match is None:
    raise ValueError('MQTT topic violates the frozen template')
raw = json.loads(payload)
status = status_from_mapping(normalized)
if status.station_id != match.group('station_id'):
    raise ValueError('MQTT topic station_id differs from payload')
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `match = _MQTT_TOPIC.fullmatch(topic)` | 使用fullmatch而非前缀命中。 | 改成search会接受嵌入恶意路径。 |
| 2 | `if match is None:` | 匹配失败进入拒绝分支。 | 删掉会对None取group或继续执行。 |
| 3 | `    raise ValueError('MQTT topic violates the frozen template')` | 稳定错误发生在JSON/Repository之前。 | 只记录日志继续会放过错误Topic。 |
| 4 | `raw = json.loads(payload)` | Topic通过后才解析Payload。 | 先解析不一定危险但会浪费并扩大攻击面。 |
| 5 | `status = status_from_mapping(normalized)` | 先建立经过合同校验的状态对象。 | 直接读raw字段会绕过合同。 |
| 6 | `if status.station_id != match.group('station_id'):` | 比较路由身份与内容身份。 | 省略会让跨站数据污染。 |
| 7 | `    raise ValueError('MQTT topic station_id differs from payload')` | 冲突在任何保存前拒绝。 | 静默改ID会破坏审计来源。 |

### 简单案例

标准Topic提取station-A并与Payload一致，归一化通过。

> **这一段想教会我什么**：路由身份是合同的一部分。

### 中等案例

`public/write_plc`、v2、空station、额外层级和发布通配符都拒绝。

> **这一段想教会我什么**：严格模板不是字符串洁癖，而是阻断写旁路和漂移。

### 困难案例

合法Topic写station-A、Payload写station-B，整条消息拒绝且Repository不变。

> **这一段想教会我什么**：身份冲突不能用“容错覆盖”修复。

## 2.3 知识点总结

- 唯一Topic完整匹配。
- 发布Topic不含通配符。
- station ID有字符/长度边界。
- Topic/Payload必须一致。
- 冲突零副作用。

## 2.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 完整匹配 | re.fullmatch | Pattern.matcher.matches |
| 缺失结果 | None | Optional |
| 稳定模板 | 模块常量 | static final |
| 不等价处 | regex不配置Broker ACL | Pattern也不证明消息收发 |

## 2.5 动手实验

- **正常/边界实验：** 复跑Topic模板、wrong topic和station mismatch三个测试，记录M和各自失败语义。
- **破坏实验：** 把fullmatch改为match并加入额外 `/write` 用例，预期测试变红；恢复后diff并重跑MQTT测试集。

---

# 知识单元 3：冻结Payload Schema与Adapter来源——“外部JSON不能自己给自己盖“可信来源”印章”

## 3.0 运行验证（本机实测输出）

**实际发生了什么：** MQTT归一化、非法JSON、QoS、合同字段/类型/时间/温度测试在44项中通过（M）。

**证明了什么：** 固定输入会由Adapter覆盖received_timestamp与source_protocol，并交给统一合同校验。

**没有证明什么：** 不证明真实Paho反序列化、字节编码、超大Payload或网络安全配置。

## 3.1 开篇点题

**本单元教什么：** 让Publisher提供source time，Gateway记录received time，来源协议由Adapter事实冻结。

**递进：** JSON object → 添加接收时间/来源 → 11字段合同 → station一致性

**一句总结：** Payload可以报数据，但不能自称自己来自另一条协议。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>W07_D02 单元3 冻结Payload Schema与Adapter来源</title>
<desc>Payload可以报数据，但不能自称自己来自另一条协议。；四层各有职责与禁止项；固定JSON输入=M；真实客户端、编码与网络Payload=P</desc>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">Payload可以报数据，但不能自称自己来自另一条协议。</text>
<rect x="40" y="44" width="600" height="34" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="60" y="66" font-size="12" font-weight="500" fill="#0C447C">原始JSON</text>
<text x="205" y="66" font-size="11" fill="#185FA5">Publisher字段</text>
<text x="435" y="66" font-size="11" fill="#185FA5">边界：不可信</text>
<rect x="40" y="88" width="600" height="34" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="60" y="110" font-size="12" font-weight="500" fill="#27500A">MQTT Adapter</text>
<text x="205" y="110" font-size="11" fill="#3B6D11">记录received time</text>
<text x="435" y="110" font-size="11" fill="#3B6D11">边界：来源固定MQTT</text>
<rect x="40" y="132" width="600" height="34" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="154" font-size="12" font-weight="500" fill="#633806">合同校验</text>
<text x="205" y="154" font-size="11" fill="#BA7517">11字段/枚举/finite</text>
<text x="435" y="154" font-size="11" fill="#BA7517">边界：拒绝缺失</text>
<rect x="40" y="176" width="600" height="34" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="198" font-size="12" font-weight="500" fill="#3C3489">业务状态</text>
<text x="205" y="198" font-size="11" fill="#534AB7">不可变对象</text>
<text x="435" y="198" font-size="11" fill="#534AB7">边界：只到Gateway</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="250" font-size="12" font-weight="500" fill="#633806">禁止跨层：信任Payload的source_protocol、补造缺失source time或把bool当sequence</text>
<text x="60" y="270" font-size="11" fill="#7A5A1E">当前证据：固定JSON输入=M；真实客户端、编码与网络Payload=P</text>
</svg>

> 这张图想钉住：Payload可以报数据，但不能自称自己来自另一条协议。

## 3.2 逐行拆解

#### 本单元代码锚点

以下是参考实现 `MqttStatusAdapter.normalize` 的规范化片段；它是本单元的核心片段，依赖参考工程中已导入的类型与常量。

```python
raw = json.loads(payload)
if not isinstance(raw, dict):
    raise ValueError('MQTT payload root must be an object')
normalized = dict(raw)
normalized['received_timestamp'] = received_timestamp.isoformat()
normalized['source_protocol'] = 'MQTT'
status = status_from_mapping(normalized)
return MqttEnvelope(status=status, qos=qos, retained=retained)
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `raw = json.loads(payload)` | 用标准JSON解析器处理文本。 | 手写半个parser会漏转义与类型。 |
| 2 | `if not isinstance(raw, dict):` | 根类型必须是对象。 | 省略会在后续键访问异常。 |
| 3 | `    raise ValueError('MQTT payload root must be an object')` | 数组/标量立即拒绝。 | 默认空对象会伪造缺失值。 |
| 4 | `normalized = dict(raw)` | 复制输入，避免原地篡改raw。 | 原地改raw会丢失事故现场。 |
| 5 | `normalized['received_timestamp'] = received_timestamp.isoformat()` | 接收侧记录自己的时间。 | 信任Publisher的received time会伪造链路延迟。 |
| 6 | `normalized['source_protocol'] = 'MQTT'` | 来源由当前Adapter冻结。 | 信任Payload会造成来源欺骗。 |
| 7 | `status = status_from_mapping(normalized)` | 复用统一11字段合同。 | 单独校验会让协议规则漂移。 |
| 8 | `return MqttEnvelope(status=status, qos=qos, retained=retained)` | 只返回Envelope，不产生Repository副作用。 | 在此保存会绕过Gateway风险门。 |

### 简单案例

完整合法Payload归一化为source_protocol=MQTT。

> **这一段想教会我什么**：协议来源属于接收Adapter事实。

### 中等案例

JSON根为数组、缺字段、sequence=True或NaN温度分别拒绝。

> **这一段想教会我什么**：解析成功只是语法事实，业务合同仍需严格校验。

### 困难案例

恶意Payload自称OPC_UA，Adapter覆盖为MQTT并保留原始输入用于审计。

> **这一段想教会我什么**：不可信输入不能决定自己的信任来源。

## 3.3 知识点总结

- received time由接收侧记录。
- source time来自设备事件。
- 协议来源由Adapter冻结。
- raw保留后再规范化。
- 统一合同不分叉。

## 3.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| JSON对象 | dict | Map/DTO |
| 不可变状态 | frozen dataclass | record |
| UTC时间 | aware datetime | Instant |
| 不等价处 | json.loads无Schema | Jackson反序列化也需validator |

## 3.5 动手实验

- **正常/边界实验：** 复跑MQTT normalize与ContractTests，确认收到的是结构化对象并记录M；不要把44项总数写成真实Payload吞吐。
- **破坏实验：** 删除source_protocol覆盖，让Payload自称OPC_UA；预期来源边界测试应变红。恢复后diff并重跑。

---

# 知识单元 4：QoS 0/1/2与业务语义——“QoS保证消息交换的方式，不承包数据库和机器人副作用”

## 4.0 运行验证（本机实测输出）

**实际发生了什么：** 非法QoS=3拒绝和QoS1 Envelope归一化测试通过（M）；没有真实QoS握手、重发或Broker会话raw（P）。

**证明了什么：** M只覆盖QoS1通过与QoS3拒绝；源码S显示实现允许0/1/2。

**没有证明什么：** 不证明QoS0/QoS2专项动态行为、QoS1真实网络重复、QoS2协议流程或跨系统业务恰好一次。

## 4.1 开篇点题

**本单元教什么：** 准确区分网络交付保证与业务幂等，任何QoS都不能跳过合同、时间和质量门。

**递进：** QoS解析 → 合法范围 → 回调可能重复 → event_id幂等 → 事务边界

**一句总结：** QoS告诉你快递怎么送，不告诉你仓库是否只入账一次。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>W07_D02 单元4 QoS 0/1/2与业务语义</title>
<desc>QoS告诉你快递怎么送，不告诉你仓库是否只入账一次。；四项为平级比较，不表示升级关系；QoS值校验=M；真实握手/重发/Session=P</desc>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">QoS告诉你快递怎么送，不告诉你仓库是否只入账一次。</text>
<rect x="40" y="44" width="132" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="106" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">QoS 0</text>
<text x="106" y="86" text-anchor="middle" font-size="11" fill="#185FA5">最多一次</text>
<text x="106" y="104" text-anchor="middle" font-size="11" fill="#185FA5">可能丢</text>
<rect x="196" y="44" width="132" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="262" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">QoS 1</text>
<text x="262" y="86" text-anchor="middle" font-size="11" fill="#3B6D11">至少一次</text>
<text x="262" y="104" text-anchor="middle" font-size="11" fill="#3B6D11">可能重复</text>
<rect x="352" y="44" width="132" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="418" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">QoS 2</text>
<text x="418" y="86" text-anchor="middle" font-size="11" fill="#BA7517">协议交换去重</text>
<text x="418" y="104" text-anchor="middle" font-size="11" fill="#BA7517">非全局事务</text>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">业务幂等</text>
<text x="574" y="86" text-anchor="middle" font-size="11" fill="#534AB7">event_id/约束</text>
<text x="574" y="104" text-anchor="middle" font-size="11" fill="#534AB7">所有QoS都需要</text>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">禁止混同：把QoS1写成exactly-once，或因QoS2删除业务幂等</text>
<text x="60" y="190" font-size="11" fill="#7A5A1E">四张卡是不同职责或证据面，不存在“越往右越高级”</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">当前边界：QoS值校验=M；真实握手/重发/Session=P</text>
<text x="60" y="270" font-size="11" fill="#534AB7">选择依据是“要证明什么”，不是“哪个名词更像生产系统”</text>
</svg>

> 这张图想钉住：QoS告诉你快递怎么送，不告诉你仓库是否只入账一次。

## 4.2 逐行拆解

#### 本单元代码锚点

以下是参考Adapter的QoS范围门；它是本单元的核心片段，依赖参考工程中已导入的类型与常量。

```python
def validate_qos(qos):
    allowed = frozenset({0, 1, 2})
    if isinstance(qos, bool):
        raise ValueError('MQTT QoS is invalid')
    if qos not in allowed:
        raise ValueError('MQTT QoS is invalid')
    return qos
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def validate_qos(qos):` | 独立函数只验证协议枚举值。 | 若函数顺便commit会混合边界。 |
| 2 | `    allowed = frozenset({0, 1, 2})` | 不可变集合冻结0/1/2。 | 加入3会接受不存在的等级。 |
| 3 | `    if isinstance(qos, bool):` | 显式拒绝Python bool/int陷阱。 | 删掉会接受True作为1。 |
| 4 | `        raise ValueError('MQTT QoS is invalid')` | 布尔QoS没有协议意义。 | 静默转成1会洗白类型错误。 |
| 5 | `    if qos not in allowed:` | 剩余非法整数或类型拒绝。 | 默认成0会隐藏发送方缺陷。 |
| 6 | `        raise ValueError('MQTT QoS is invalid')` | 使用稳定错误码/文本。 | 随机文本难以聚合审计。 |
| 7 | `    return qos` | 合法值原样返回，不推导业务成功。 | 返回ACCEPTED会越权推导。 |

### 简单案例

qos=1通过格式门，但消息仍经过event_id与sequence。

> **这一段想教会我什么**：合法QoS只是进入业务校验的资格。

### 中等案例

同一业务事件在重发时保持同event_id，第二次DUPLICATE。

> **这一段想教会我什么**：至少一次交付要求业务身份稳定。

### 困难案例

保存状态后ACK前崩溃，恢复时需持久化唯一约束/Outbox；内存set不足。

> **这一段想教会我什么**：业务恰好一次是事务设计问题，不是QoS标签。

## 4.3 知识点总结

- QoS1允许重复。
- QoS2不等于全局事务。
- 非法QoS拒绝。
- 所有QoS都过业务门。
- 网络行为保持P。

## 4.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| QoS枚举 | Enum/int validator | enum |
| 业务幂等 | set/unique key | Set/unique constraint |
| 事务边界 | Repository/Outbox | transactional outbox |
| 不等价处 | 回调不等于commit | client ACK不等于DB提交 |

## 4.5 动手实验

- **正常/边界实验：** 复跑invalid QoS与QoS1 normalize测试，报告中写清只覆盖固定输入；真实重复需localhost Broker另验。
- **破坏实验：** 把allowed加入3或删除bool检查，预期非法QoS测试变红；恢复并diff。

---

# 知识单元 5：event_id幂等门与副作用顺序——“同一张业务收据第二次出现，只能认出来，不能再入一次账”

## 5.0 运行验证（本机实测输出）

**实际发生了什么：** `test_qos1_duplicate_is_idempotent`与Gateway duplicate测试通过（M）。

**证明了什么：** M证明同一event_id首次ACCEPTED、再次DUPLICATE；源码S显示拒绝结果candidate=False。

**没有证明什么：** 不证明进程重启后持久幂等、数据库唯一约束或并发竞态；现有duplicate测试也未专项断言save count与candidate。

## 5.1 开篇点题

**本单元教什么：** 把重复识别放在Repository和巡检候选之前，并只对成功接受的事件commit。

**递进：** classify event_id → 其余风险门 → save → commit → candidate

**一句总结：** 幂等钥匙要在开门前核对，但只有交易成功后才登记已使用。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>W07_D02 单元5 event_id幂等门与副作用顺序</title>
<desc>幂等钥匙要在开门前核对，但只有交易成功后才登记已使用。；风险：先产生候选再去重，或在stale/BAD消息上提前commit；证据边界：内存重复与零候选=M；重启/并发/数据库=P</desc>
<defs><marker id="w07_d02u5a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">幂等钥匙要在开门前核对，但只有交易成功后才登记已使用。</text>
<rect x="40" y="44" width="132" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="106" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">classify</text>
<text x="106" y="86" text-anchor="middle" font-size="11" fill="#185FA5">event_id是否见过</text>
<text x="106" y="104" text-anchor="middle" font-size="11" fill="#185FA5">先于副作用</text>
<rect x="196" y="44" width="132" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="262" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">其余门</text>
<text x="262" y="86" text-anchor="middle" font-size="11" fill="#3B6D11">sequence/time/quality</text>
<text x="262" y="104" text-anchor="middle" font-size="11" fill="#3B6D11">失败不commit</text>
<rect x="352" y="44" width="132" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="418" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">save</text>
<text x="418" y="86" text-anchor="middle" font-size="11" fill="#BA7517">持久化状态</text>
<text x="418" y="104" text-anchor="middle" font-size="11" fill="#BA7517">可能失败</text>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">commit</text>
<text x="574" y="86" text-anchor="middle" font-size="11" fill="#534AB7">登记event/sequence</text>
<text x="574" y="104" text-anchor="middle" font-size="11" fill="#534AB7">save后发生</text>
<line x1="174" y1="82" x2="192" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u5a)"/>
<line x1="330" y1="82" x2="348" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u5a)"/>
<line x1="486" y1="82" x2="504" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u5a)"/>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">风险：先产生候选再去重，或在stale/BAD消息上提前commit</text>
<text x="60" y="190" font-size="11" fill="#7A5A1E">失败时停止在当前门前，不允许先产生副作用再补校验</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">证据：内存重复与零候选=M；重启/并发/数据库=P</text>
<text x="60" y="270" font-size="11" fill="#534AB7">Java 对照也必须保留协议层与业务层的不等价边界</text>
</svg>

> 这张图想钉住：幂等钥匙要在开门前核对，但只有交易成功后才登记已使用。

## 5.2 逐行拆解

#### 本单元代码锚点

以下是参考实现 `IdempotencyGate` 的核心片段；它是本单元的核心片段，依赖参考工程中已导入的类型与常量。

```python
def classify(self, status):
    if status.event_id in self._event_ids:
        return GatewayDecision.DUPLICATE
    previous = self._last_sequence.get(status.station_id)
    if previous is not None and status.sequence <= previous:
        return GatewayDecision.OUT_OF_ORDER
    return GatewayDecision.ACCEPTED
def commit(self, status):
    self._event_ids.add(status.event_id)
    self._last_sequence[status.station_id] = status.sequence
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def classify(self, status):` | 纯分类不改变内部状态。 | 分类时修改状态会让后续门失败也被吞掉。 |
| 2 | `    if status.event_id in self._event_ids:` | 先识别同一业务事件重投。 | 省略会重复保存和提议。 |
| 3 | `        return GatewayDecision.DUPLICATE` | 返回稳定DUPLICATE。 | 返回ACCEPTED会重触发。 |
| 4 | `    previous = self._last_sequence.get(status.station_id)` | 序列按工作站分别读取。 | 使用全局sequence会串站。 |
| 5 | `    if previous is not None and status.sequence <= previous:` | 不同ID的旧状态仍拒绝。 | 用<会接受相等sequence。 |
| 6 | `        return GatewayDecision.OUT_OF_ORDER` | 返回OUT_OF_ORDER区分诊断。 | 都报DUPLICATE会丢诊断。 |
| 7 | `    return GatewayDecision.ACCEPTED` | 两道身份门通过才是候选接受。 | 提前写Repository会打乱顺序。 |
| 8 | `def commit(self, status):` | commit与classify分离。 | 自动commit会污染失败消息。 |
| 9 | `    self._event_ids.add(status.event_id)` | 成功后记录event ID。 | 在save前add会吞掉数据库重试。 |
| 10 | `    self._last_sequence[status.station_id] = status.sequence` | 同一时刻提交每站最新sequence。 | 漏更新会允许旧事件倒退。 |

### 简单案例

evt-1首次接受，第二次DUPLICATE，save count保持1。

> **这一段想教会我什么**：幂等要用副作用计数证明，而不只看返回枚举。

### 中等案例

新event ID但相同sequence，返回OUT_OF_ORDER。

> **这一段想教会我什么**：event_id与sequence解决不同风险。

### 困难案例

Repository save抛错时不得commit；下次重试仍应有机会处理。

> **这一段想教会我什么**：副作用顺序决定失败后的可恢复性。

## 5.3 知识点总结

- classify必须纯。
- commit只在save后。
- duplicate零副作用。
- event_id跨重投稳定。
- 内存幂等不耐重启。

## 5.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 幂等集合 | set | HashSet |
| 唯一约束 | Repository设计 | unique index |
| 提交顺序 | save后commit | transaction/Outbox |
| 不等价处 | set非持久事务 | ConcurrentHashMap也非DB约束 |

## 5.5 动手实验

- **正常/边界实验：** 复跑duplicate测试，并用Repository/latest与candidate=False核对副作用不增加。
- **破坏实验：** 把commit移到fresh/quality门前，新增stale后同ID修正用例应变红；恢复后diff。

---

# 知识单元 6：per-station sequence与乱序拒绝——“event_id认同一封信，sequence防另一封旧信倒退最新状态”

## 6.0 运行验证（本机实测输出）

**实际发生了什么：** duplicate/out-of-order联合测试通过（M），覆盖首次sequence=2、重复和新ID旧sequence=1。

**证明了什么：** M证明新ID的更小sequence会OUT_OF_ORDER；源码S显示比较使用<=，相等也应拒绝。

**没有证明什么：** 不证明相等sequence专项动态用例、多线程原子比较更新、设备重启epoch或sequence溢出策略。

## 6.1 开篇点题

**本单元教什么：** 让不同工作站各自单调前进，并把重启归零当作需要新合同的异常。

**递进：** 查station last → 严格大于 → 所有门通过 → save/commit

**一句总结：** 每个工作站有自己的页码；新封面不能让旧页重新成为最后一页。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>W07_D02 单元6 per-station sequence与乱序拒绝</title>
<desc>每个工作站有自己的页码；新封面不能让旧页重新成为最后一页。；三个输入共同决定门禁，缺一失败；单线程内存顺序门=M；并发/重启epoch/持久化=P</desc>
<defs><marker id="w07_d02u6g" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">每个工作站有自己的页码；新封面不能让旧页重新成为最后一页。</text>
<rect x="40" y="44" width="170" height="66" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="125" y="67" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">station身份</text>
<text x="125" y="88" text-anchor="middle" font-size="11" fill="#185FA5">每站独立key · 不能全局共享</text>
<line x1="125" y1="112" x2="340" y2="132" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u6g)"/>
<rect x="230" y="44" width="170" height="66" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="315" y="67" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">last sequence</text>
<text x="315" y="88" text-anchor="middle" font-size="11" fill="#3B6D11">已接受最大值 · 不是收到最大值</text>
<line x1="315" y1="112" x2="340" y2="132" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u6g)"/>
<rect x="420" y="44" width="170" height="66" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="505" y="67" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">strict newer</text>
<text x="505" y="88" text-anchor="middle" font-size="11" fill="#BA7517">new大于last · 相等也拒绝</text>
<line x1="505" y1="112" x2="340" y2="132" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u6g)"/>
<rect x="230" y="132" width="220" height="42" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="340" y="150" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">commit</text>
<text x="340" y="166" text-anchor="middle" font-size="11" fill="#534AB7">成功后更新 · 失败不污染</text>
<rect x="40" y="188" width="600" height="42" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="214" font-size="12" font-weight="500" fill="#633806">红线：使用全局last、接受相等sequence或把设备重启归零自动当合法</text>
<rect x="40" y="242" width="600" height="42" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="268" font-size="12" font-weight="500" fill="#3C3489">证据限制：单线程内存顺序门=M；并发/重启epoch/持久化=P</text>
</svg>

> 这张图想钉住：每个工作站有自己的页码；新封面不能让旧页重新成为最后一页。

## 6.2 逐行拆解

#### 本单元代码锚点

以下是从参考顺序分类逻辑提炼的教学核心片段；它是本单元的核心片段，依赖参考工程中已导入的类型与常量。

```python
previous = self._last_sequence.get(status.station_id)
if previous is not None:
    if status.sequence <= previous:
        return GatewayDecision.OUT_OF_ORDER
return GatewayDecision.ACCEPTED
def commit_sequence(self, status):
    self._last_sequence[status.station_id] = status.sequence
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `previous = self._last_sequence.get(status.station_id)` | 用station_id查各自最后序列。 | 全局key会让station-A污染B。 |
| 2 | `if previous is not None:` | 首次消息没有旧值，可继续。 | 把None当0会拒绝合法sequence 0或混淆合同。 |
| 3 | `    if status.sequence <= previous:` | 严格大于才算更新。 | 改成<会接受相等。 |
| 4 | `        return GatewayDecision.OUT_OF_ORDER` | 相等和倒退统一拒绝。 | 返回DUPLICATE会混淆不同event ID。 |
| 5 | `return GatewayDecision.ACCEPTED` | 通过顺序门仍要过时间/质量。 | 直接save会跳过后续门。 |
| 6 | `def commit_sequence(self, status):` | 提交函数与检查分离。 | 自动调用会污染stale/BAD。 |
| 7 | `    self._last_sequence[status.station_id] = status.sequence` | 只在全部成功后更新该站最大值。 | 更新错key会跨站倒退。 |

### 简单案例

station-A序列10、11接受，11和9拒绝。

> **这一段想教会我什么**：单调门必须严格大于。

### 中等案例

station-A到100不影响station-B首次sequence=1。

> **这一段想教会我什么**：顺序状态必须按业务实体分区。

### 困难案例

设备重启归零但合同没有boot_id，当前保守OUT_OF_ORDER并转人工恢复。

> **这一段想教会我什么**：没有epoch就不能靠猜测修改单调规则。

## 6.3 知识点总结

- per-station而非全局。
- 相等也算乱序。
- commit在所有门后。
- 设备重启需要epoch。
- 并发原子性仍P。

## 6.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 每站映射 | dict | Map |
| 严格比较 | > | compareTo > 0 |
| 原子更新 | 锁/数据库 | transaction/compute |
| 不等价处 | dict操作组合非原子 | ConcurrentMap仍需业务CAS |

## 6.5 动手实验

- **正常/边界实验：** 构造A:10/11/11/9和B:1的表驱动实验；若使用现有联合测试，只声明已覆盖其实际样本。
- **破坏实验：** 把 `<=` 改成 `<`，预期相等sequence用例变红；恢复并diff。

---

# 知识单元 7：Retained与source_timestamp新鲜度——“新订阅者刚收到的，可能是Broker保存了很久的旧照片”

## 7.0 运行验证（本机实测输出）

**实际发生了什么：** `test_retained_flag_does_not_make_stale_data_fresh`通过（M）：十分钟前source time且retained=True被Gateway判STALE。

**证明了什么：** 固定Envelope证明Retained标志不会绕过source-time新鲜度门。

**没有证明什么：** 不证明Broker真的保存/投递Retained、Retain标志来源或时钟同步。

## 7.1 开篇点题

**本单元教什么：** 让retained只作为诊断元数据，接受规则始终依赖source_timestamp、future与quality。

**递进：** 收到Envelope → 读取source time → future/stale → quality → 接受；retained不豁免

**一句总结：** “刚收到”说的是快递到达时间，不是照片拍摄时间。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>W07_D02 单元7 Retained与source_timestamp新鲜度</title>
<desc>“刚收到”说的是快递到达时间，不是照片拍摄时间。；风险：使用received time洗白旧Retained，或future被截断为age=0；证据边界：stale Retained固定输入=M；真实Broker Retain行为=P</desc>
<defs><marker id="w07_d02u7a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">“刚收到”说的是快递到达时间，不是照片拍摄时间。</text>
<rect x="40" y="44" width="132" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="106" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">Retained</text>
<text x="106" y="86" text-anchor="middle" font-size="11" fill="#185FA5">Broker最后消息</text>
<text x="106" y="104" text-anchor="middle" font-size="11" fill="#185FA5">仅元数据</text>
<rect x="196" y="44" width="132" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="262" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">source time</text>
<text x="262" y="86" text-anchor="middle" font-size="11" fill="#3B6D11">设备事件时间</text>
<text x="262" y="104" text-anchor="middle" font-size="11" fill="#3B6D11">决定年龄</text>
<rect x="352" y="44" width="132" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="418" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">freshness</text>
<text x="418" y="86" text-anchor="middle" font-size="11" fill="#BA7517">future/stale</text>
<text x="418" y="104" text-anchor="middle" font-size="11" fill="#BA7517">独立拒绝</text>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">Gateway</text>
<text x="574" y="86" text-anchor="middle" font-size="11" fill="#534AB7">不保存旧值</text>
<text x="574" y="104" text-anchor="middle" font-size="11" fill="#534AB7">候选=False</text>
<line x1="174" y1="82" x2="192" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u7a)"/>
<line x1="330" y1="82" x2="348" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u7a)"/>
<line x1="486" y1="82" x2="504" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u7a)"/>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">风险：使用received time洗白旧Retained，或future被截断为age=0</text>
<text x="60" y="190" font-size="11" fill="#7A5A1E">失败时停止在当前门前，不允许先产生副作用再补校验</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">证据：stale Retained固定输入=M；真实Broker Retain行为=P</text>
<text x="60" y="270" font-size="11" fill="#534AB7">Java 对照也必须保留协议层与业务层的不等价边界</text>
</svg>

> 这张图想钉住：“刚收到”说的是快递到达时间，不是照片拍摄时间。

## 7.2 逐行拆解

#### 本单元代码锚点

以下是参考合同 `age_seconds/is_fresh` 的核心片段；它是本单元的核心片段，依赖参考工程中已导入的类型与常量。

```python
def age_seconds(self, now):
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError('now must be timezone-aware')
    age = (now - self.source_timestamp).total_seconds()
    if age < 0:
        raise ValueError('source_timestamp is in the future')
    return age
def is_fresh(self, now, max_age_seconds):
    return self.age_seconds(now) <= max_age_seconds
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def age_seconds(self, now):` | 年龄计算只有一个权威入口。 | 多处计算会产生不同口径。 |
| 2 | `    if now.tzinfo is None or now.utcoffset() is None:` | 调用方now必须带时区。 | 忽略utcoffset会接受伪aware对象。 |
| 3 | `        raise ValueError('now must be timezone-aware')` | 拒绝naive时间避免本地时区猜测。 | 默认UTC可能掩盖发送方错误。 |
| 4 | `    age = (now - self.source_timestamp).total_seconds()` | 只使用source time计算年龄。 | 用received time会洗白旧值。 |
| 5 | `    if age < 0:` | 负年龄单独分支。 | max(0, age)会把future放行。 |
| 6 | `        raise ValueError('source_timestamp is in the future')` | future不是fresh，直接抛稳定错误。 | 返回0会误判新鲜。 |
| 7 | `    return age` | 合法年龄返回秒数。 | 返回绝对值会隐藏时钟问题。 |
| 8 | `def is_fresh(self, now, max_age_seconds):` | 阈值检查复用同一年龄语义。 | 重复计算可能边界漂移。 |
| 9 | `    return self.age_seconds(now) <= max_age_seconds` | 比较结果不查看retained标志。 | retained=True特批会接受十分钟前数据。 |

### 简单案例

retained=True、source 2秒前、阈值5秒，可继续后续门。

> **这一段想教会我什么**：Retained本身既不加分也不减分，新鲜度独立判断。

### 中等案例

received是现在、source是十分钟前，返回STALE且不保存。

> **这一段想教会我什么**：双时间戳防止网络到达时间覆盖设备事实。

### 困难案例

source比now快30秒，返回future错误并检查时钟，不截断为0。

> **这一段想教会我什么**：时间异常要可见，不能用容错制造假新鲜。

## 7.3 知识点总结

- Retained不等于fresh。
- 新鲜度用source time。
- future单独拒绝。
- received time保留但不洗白。
- 真实Retain仍P。

## 7.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 时间点 | aware datetime | Instant |
| 时长 | timedelta | Duration |
| Retained元数据 | bool | boolean |
| 不等价处 | 固定bool不证明Broker行为 | 客户端flag也需真实收发raw |

## 7.5 动手实验

- **正常/边界实验：** 复跑stale Retained测试，核对decision=STALE和Repository为空；记录M而不是R-PROTO。
- **破坏实验：** 把新鲜度改用received_timestamp，预期旧Retained测试变红；恢复并diff。

---

# 知识单元 8：Last Will与连接状态不确定——“LWT只说客户端失联，不替设备、PLC或安全回路作证”

## 8.0 运行验证（本机实测输出）

**实际发生了什么：** `test_lwt_only_reports_connection_state`通过（M）：connected=False映射CONNECTION_LOST且proves_device_fault=False。

**证明了什么：** 纯函数能把连接通知与设备故障分开。

**没有证明什么：** 不证明Broker实际发布Will、正常disconnect、Broker故障场景或物理设备状态。

## 8.1 开篇点题

**本单元教什么：** 使用独立ConnectivityNotice类型，禁止把LWT塞进WorkstationStatus.STOPPED或触发控制。

**递进：** 异常断连 → Broker可能发Will → ConnectivityNotice → uncertain/人工检查候选

**一句总结：** 一根网线断了，只能证明联系不上，不能证明机器停了或安全了。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>W07_D02 单元8 Last Will与连接状态不确定</title>
<desc>一根网线断了，只能证明联系不上，不能证明机器停了或安全了。；风险：LWT offline映射STOPPED、安全或PLC故障，并自动派发机器人/复位；证据边界：连接通知纯函数=M；真实Will/断网/Broker行为=P</desc>
<defs><marker id="w07_d02u8a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">一根网线断了，只能证明联系不上，不能证明机器停了或安全了。</text>
<rect x="40" y="44" width="132" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="106" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">连接异常</text>
<text x="106" y="86" text-anchor="middle" font-size="11" fill="#185FA5">client失联</text>
<text x="106" y="104" text-anchor="middle" font-size="11" fill="#185FA5">非设备状态</text>
<rect x="196" y="44" width="132" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="262" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">LWT</text>
<text x="262" y="86" text-anchor="middle" font-size="11" fill="#3B6D11">Broker依约发布</text>
<text x="262" y="104" text-anchor="middle" font-size="11" fill="#3B6D11">也可能不可见</text>
<rect x="352" y="44" width="132" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="418" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">Notice</text>
<text x="418" y="86" text-anchor="middle" font-size="11" fill="#BA7517">CONNECTION_LOST</text>
<text x="418" y="104" text-anchor="middle" font-size="11" fill="#BA7517">三类事实均false</text>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">上层</text>
<text x="574" y="86" text-anchor="middle" font-size="11" fill="#534AB7">标uncertain</text>
<text x="574" y="104" text-anchor="middle" font-size="11" fill="#534AB7">不发控制</text>
<line x1="174" y1="82" x2="192" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u8a)"/>
<line x1="330" y1="82" x2="348" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u8a)"/>
<line x1="486" y1="82" x2="504" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u8a)"/>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">风险：LWT offline映射STOPPED、安全或PLC故障，并自动派发机器人/复位</text>
<text x="60" y="190" font-size="11" fill="#7A5A1E">失败时停止在当前门前，不允许先产生副作用再补校验</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">证据：连接通知纯函数=M；真实Will/断网/Broker行为=P</text>
<text x="60" y="270" font-size="11" fill="#534AB7">Java 对照也必须保留协议层与业务层的不等价边界</text>
</svg>

> 这张图想钉住：一根网线断了，只能证明联系不上，不能证明机器停了或安全了。

## 8.2 逐行拆解

#### 本单元代码锚点

以下是参考实现 `interpret_lwt` 的核心片段；它是本单元的核心片段，依赖参考工程中已导入的类型与常量。

```python
def interpret_lwt(client_connected):
    state = ('CONNECTED' if client_connected
             else 'CONNECTION_LOST')
    return ConnectivityNotice(
        source='MQTT_LWT',
        connection_state=state,
        proves_device_fault=False)
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def interpret_lwt(client_connected):` | 函数只解释连接输入。 | 若同时操作Gateway会跨边界。 |
| 2 | `    state = ('CONNECTED' if client_connected` | 正常连接映射为CONNECTED。 | 把True映射RUNNING会伪造设备状态。 |
| 3 | `             else 'CONNECTION_LOST')` | 异常断开映射独立连接状态。 | 映射STOPPED会越级推断。 |
| 4 | `    return ConnectivityNotice(` | 返回专用类型而非设备状态。 | 复用WorkstationStatus会混淆两种证据。 |
| 5 | `        source='MQTT_LWT',` | 来源清楚标记LWT。 | 省略来源难以审计。 |
| 6 | `        connection_state=state,` | 连接状态使用稳定枚举文本。 | 自由文本会产生漂移。 |
| 7 | `        proves_device_fault=False)` | 明确否定设备故障证明力。 | 改True会让断线冒充设备故障。 |

### 简单案例

收到offline Will，记录CONNECTION_LOST并把可见性标uncertain。

> **这一段想教会我什么**：连接异常只改变连接观察面。

### 中等案例

正常disconnect可能没有Will；仍需心跳和source-time新鲜度。

> **这一段想教会我什么**：没收到LWT不是在线证明。

### 困难案例

Broker自身不可用时消费者也可能收不到Will，多证据仍不能推出物理安全。

> **这一段想教会我什么**：缺失的连接信号只能扩大不确定性，不能触发危险动作。

## 8.3 知识点总结

- LWT是连接证据。
- 独立类型不污染设备状态。
- 没收到LWT不等于在线。
- LWT不触发工业写。
- 真实异常断线保持P。

## 8.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 连接通知 | frozen dataclass | record/sealed type |
| 三态可见性 | Enum | enum |
| 解释函数 | pure function | static mapper |
| 不等价处 | 对象不证明Broker已发Will | Paho回调也不证明物理状态 |

## 8.5 动手实验

- **正常/边界实验：** 复跑LWT测试，核对connection_state与proves_device_fault两个断言；不要扩写成安全/PLC也已动态验证。
- **破坏实验：** 把proves_device_fault默认改True，预期LWT测试变红；恢复后diff。另列未来localhost Broker异常断线补验步骤。

---

# 知识单元 9：Session、重连与审计——“重连像洪水退后开闸，旧消息、重复和新消息会一起涌来”

## 9.0 运行验证（本机实测输出）

**实际发生了什么：** 当前参考工程没有MQTT Session或重连实现/专项测试（P）；Gateway接受/拒绝审计与JSONL单行对象测试通过（M）。

**证明了什么：** 可以证明固定决策会形成审计事件，并有event_id、station、reason与source_protocol。

**没有证明什么：** 不证明clean start、session expiry、离线积压、重连顺序或Broker持久会话。

## 9.1 开篇点题

**本单元教什么：** 把重连输入重新送入同一风险流水线，并用稳定reason记录每条消息，而不是按到达顺序盲放。

**递进：** 重连 → 积压/重复混入 → 完整风险门 → ACCEPT/DUPLICATE/STALE审计

**一句总结：** 重连只是水管恢复，不是历史消息自动变成现在。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>W07_D02 单元9 Session、重连与审计</title>
<desc>重连只是水管恢复，不是历史消息自动变成现在。；三个输入共同决定门禁，缺一失败；审计文件=M；真实Session、积压和重连=P</desc>
<defs><marker id="w07_d02u9g" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">重连只是水管恢复，不是历史消息自动变成现在。</text>
<rect x="40" y="44" width="170" height="66" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="125" y="67" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">重连输入</text>
<text x="125" y="88" text-anchor="middle" font-size="11" fill="#185FA5">积压+新消息 · 顺序不可信</text>
<line x1="125" y1="112" x2="340" y2="132" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u9g)"/>
<rect x="230" y="44" width="170" height="66" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="315" y="67" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">风险门</text>
<text x="315" y="88" text-anchor="middle" font-size="11" fill="#3B6D11">ID/seq/time/quality · 每条重验</text>
<line x1="315" y1="112" x2="340" y2="132" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u9g)"/>
<rect x="420" y="44" width="170" height="66" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="505" y="67" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">审计</text>
<text x="505" y="88" text-anchor="middle" font-size="11" fill="#BA7517">decision/reason · 不写凭据</text>
<line x1="505" y1="112" x2="340" y2="132" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u9g)"/>
<rect x="230" y="132" width="220" height="42" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="340" y="150" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">Session结论</text>
<text x="340" y="166" text-anchor="middle" font-size="11" fill="#534AB7">网络行为 · 当前P</text>
<rect x="40" y="188" width="600" height="42" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="214" font-size="12" font-weight="500" fill="#633806">红线：重连后清空幂等、按到达顺序全接受，或把JSONL写成MQTT Session证据</text>
<rect x="40" y="242" width="600" height="42" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="268" font-size="12" font-weight="500" fill="#3C3489">证据限制：审计文件=M；真实Session、积压和重连=P</text>
</svg>

> 这张图想钉住：重连只是水管恢复，不是历史消息自动变成现在。

## 9.2 逐行拆解

#### 本单元代码锚点

以下是参考实现审计记录入口的核心片段；它是本单元的核心片段，依赖参考工程中已导入的类型与常量。

```python
def _record(self, status, now, decision, reason):
    event = AuditEvent(
        audit_id=str(uuid4()),
        station_id=status.station_id,
        occurred_at=now,
        decision=decision.value,
        reason=reason,
        event_id=status.event_id,
        source_protocol=status.source_protocol)
    self._audit.record(event)
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def _record(self, status, now, decision, reason):` | 统一私有入口记录所有决策。 | 各分支手写日志会漂移。 |
| 2 | `    event = AuditEvent(` | 先构造不可变审计对象。 | 写dict易漏字段。 |
| 3 | `        audit_id=str(uuid4()),` | 每条记录有唯一审计ID。 | 复用event_id当audit_id会混淆两种身份。 |
| 4 | `        station_id=status.station_id,` | 绑定业务工作站。 | 省略会无法按站追踪。 |
| 5 | `        occurred_at=now,` | 使用显式now便于复现。 | 内部取时间会让测试不确定。 |
| 6 | `        decision=decision.value,` | 决策枚举转稳定文本。 | 写自然语言会难聚合。 |
| 7 | `        reason=reason,` | reason说明哪个门做出决定。 | 空reason无法定位失败门。 |
| 8 | `        event_id=status.event_id,` | 保留业务事件身份。 | 省略会无法关联重投。 |
| 9 | `        source_protocol=status.source_protocol)` | 保留协议来源但不含凭据。 | 记录Token/地址会泄密。 |
| 10 | `    self._audit.record(event)` | 最后写入注入的AuditSink。 | 先写后构造完整对象会半日志。 |

### 简单案例

ACCEPTED、DUPLICATE、OUT_OF_ORDER分别保存稳定decision/reason。

> **这一段想教会我什么**：接受和拒绝都要可还原。

### 中等案例

旧Retained在重连批次中仍记STALE，不因刚到达改写时间。

> **这一段想教会我什么**：重连不改变每条消息的source-time事实。

### 困难案例

真实Broker Session补验要保存配置、expiry、断开方式、积压顺序和raw。

> **这一段想教会我什么**：网络Session是独立P项，不能由JSONL文件代替。

## 9.3 知识点总结

- 每条决策都审计。
- reason使用稳定码。
- 审计不含凭据。
- 重连消息重新过门。
- Session网络行为仍P。

## 9.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 审计值对象 | frozen dataclass | record |
| Sink端口 | Protocol | interface |
| JSONL | json标准库 | Jackson/Writer |
| 不等价处 | 真实文件不等于MQTT Session | Kafka/JMS经验也不替代MQTT raw |

## 9.5 动手实验

- **正常/边界实验：** 复跑JSONL审计测试并检查一行合法JSON；另写Session补验清单但不把清单当结果。
- **破坏实验：** 删除event_id或reason字段，预期审计完整性测试变红；恢复后diff。

---

# 知识单元 10：验证流水线、证据门禁与技术英语——“一条消息只有穿过所有门，才配拥有一次可审计副作用”

## 10.0 运行验证（本机实测输出）

**实际发生了什么：** 本轮fresh 44/44（M）、validate_static 14文件issue=0（S）、compileall exit0（S）；Broker/Session/真实Retained-LWT仍P，英语主动输出未执行（P）。

**证明了什么：** 参考实现能执行Topic、Payload、QoS、幂等、sequence、新鲜度、quality、Repository和审计合同。

**没有证明什么：** 不证明真实MQTT网络、吞吐、并发、ROS发布、数据库事务或学习者独立表达。

## 10.1 开篇点题

**本单元教什么：** 冻结风险门顺序和证据升级条件，并让技术英语准确说出Problem/Design/Evidence/Failure/Limitation/Next。

**递进：** Topic → Payload → QoS → duplicate → sequence → time → quality → save/commit/audit

**一句总结：** 安全流水线不是很多if，而是一份“失败后什么绝不能发生”的顺序合同。

<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>W07_D02 单元10 验证流水线、证据门禁与技术英语</title>
<desc>安全流水线不是很多if，而是一份“失败后什么绝不能发生”的顺序合同。；风险：交换门顺序、只看decision不查副作用，或把44项M说成Broker已验证；证据边界：完整Fallback=M/S；真实Broker/ROS/DB/个人英语=P</desc>
<defs><marker id="w07_d02u10a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">安全流水线不是很多if，而是一份“失败后什么绝不能发生”的顺序合同。</text>
<rect x="40" y="44" width="132" height="76" rx="10" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>
<text x="106" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">身份合同</text>
<text x="106" y="86" text-anchor="middle" font-size="11" fill="#185FA5">Topic/Payload</text>
<text x="106" y="104" text-anchor="middle" font-size="11" fill="#185FA5">冲突拒绝</text>
<rect x="196" y="44" width="132" height="76" rx="10" fill="#EAF3DE" stroke="#3B6D11" stroke-width="0.5"/>
<text x="262" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#27500A">交付语义</text>
<text x="262" y="86" text-anchor="middle" font-size="11" fill="#3B6D11">QoS/id/sequence</text>
<text x="262" y="104" text-anchor="middle" font-size="11" fill="#3B6D11">重复乱序拒绝</text>
<rect x="352" y="44" width="132" height="76" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="418" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#633806">事实质量</text>
<text x="418" y="86" text-anchor="middle" font-size="11" fill="#BA7517">time/quality</text>
<text x="418" y="104" text-anchor="middle" font-size="11" fill="#BA7517">旧坏拒绝</text>
<rect x="508" y="44" width="132" height="76" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="574" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">副作用</text>
<text x="574" y="86" text-anchor="middle" font-size="11" fill="#534AB7">save/commit/audit</text>
<text x="574" y="104" text-anchor="middle" font-size="11" fill="#534AB7">最后发生</text>
<line x1="174" y1="82" x2="192" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u10a)"/>
<line x1="330" y1="82" x2="348" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u10a)"/>
<line x1="486" y1="82" x2="504" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#w07_d02u10a)"/>
<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>
<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">风险：交换门顺序、只看decision不查副作用，或把44项M说成Broker已验证</text>
<text x="60" y="190" font-size="11" fill="#7A5A1E">失败时停止在当前门前，不允许先产生副作用再补校验</text>
<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>
<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">证据：完整Fallback=M/S；真实Broker/ROS/DB/个人英语=P</text>
<text x="60" y="270" font-size="11" fill="#534AB7">Java 对照也必须保留协议层与业务层的不等价边界</text>
</svg>

> 这张图想钉住：安全流水线不是很多if，而是一份“失败后什么绝不能发生”的顺序合同。

## 10.2 逐行拆解

#### 本单元代码锚点

以下是从参考Gateway处理主线提炼的教学核心片段；它是本单元的核心片段，依赖参考工程中已导入的类型与常量。

```python
def process(self, status, now):
    identity = self._idempotency.classify(status)
    if identity is not GatewayDecision.ACCEPTED:
        return self._reject(status, identity)
    if not status.is_fresh(now, self._max_age_seconds):
        return self._reject(status, GatewayDecision.STALE)
    if status.quality != 'GOOD':
        return self._reject(status, GatewayDecision.BAD_QUALITY)
    self._repository.save(status)
    self._idempotency.commit(status)
    return self._accept_and_audit(status, now)
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
| 1 | `def process(self, status, now):` | 统一入口只接收标准状态。 | 若入口接原始JSON会混入协议细节。 |
| 2 | `    identity = self._idempotency.classify(status)` | 先做业务身份与顺序分类。 | 移到save后会重复副作用。 |
| 3 | `    if identity is not GatewayDecision.ACCEPTED:` | 失败身份不进入后续门。 | 删除会让DUPLICATE继续。 |
| 4 | `        return self._reject(status, identity)` | 统一拒绝出口保证零候选并审计。 | reject中若保存会破坏合同。 |
| 5 | `    if not status.is_fresh(now, self._max_age_seconds):` | 再检查source-time新鲜度。 | 用received time会洗白旧值。 |
| 6 | `        return self._reject(status, GatewayDecision.STALE)` | stale从同一拒绝出口离开。 | 先commit会吞掉修正重试。 |
| 7 | `    if status.quality != 'GOOD':` | GOOD是接受前最后事实门。 | 忽略会保存BAD。 |
| 8 | `        return self._reject(status, GatewayDecision.BAD_QUALITY)` | BAD保持零保存。 | 返回candidate=True会危险。 |
| 9 | `    self._repository.save(status)` | 所有门通过后才保存。 | 提前save会产生半提交。 |
| 10 | `    self._idempotency.commit(status)` | 保存成功后再commit身份状态。 | 先commit后save失败不可重试。 |
| 11 | `    return self._accept_and_audit(status, now)` | 最后形成接受审计与候选结果。 | 若先候选再审计，失败会留下孤儿动作。 |

### 简单案例

新鲜GOOD QoS1状态首次ACCEPTED，save和候选各至多一次。

> **这一段想教会我什么**：正常路径也要能逐门解释。

### 中等案例

重复、相等sequence、旧Retained、BAD quality分别从对应门离开，副作用不增加。

> **这一段想教会我什么**：困难不是多写分支，而是每种失败都有稳定语义。

### 困难案例

未来补R-PROTO需保存Broker版本、配置、启动、pub/sub原始输出、QoS1重发、Retained旧值和异常断线LWT。

> **这一段想教会我什么**：证据升级必须增加真实观察面，而不是修改标签。

## 10.3 知识点总结

- 门顺序是合同。
- 所有拒绝零业务副作用。
- M/S不升级R-PROTO。
- 真实Broker补验需raw。
- 英语输出主动说限制。

## 10.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
| 流水线 | 纯函数/服务 | service + validators |
| 副作用Spy | Fake repository/counter | Mockito spy |
| 证据记录 | dataclass/hash | record/MessageDigest |
| 不等价处 | unittest绿色无网络 | JUnit绿色也无Broker事实 |

## 10.5 动手实验

- **正常/边界实验：** 复跑44项、静态和compileall，保存raw与hash；再录90秒说明，明确M/S/P与QoS1/Retained/LWT边界。
- **破坏实验：** 把save移到fresh/quality之前或把报告写成“MQTT fully verified”，预期行为测试或证据审查变红；恢复并diff。

---

# 速查卡：W07_D02 MQTT Topic、QoS、Retained与Last Will

## 1. 最诚实的证据状态

```text
参考Fallback：44/44，M
静态结构：14个Python文件，static_issues=0，S
compileall：exit 0，S
MQTT Broker、QoS重发、Retained存储和LWT异常断线：P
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
