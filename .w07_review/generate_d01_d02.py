from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Unit:
    title: str
    plain: str
    actual: str
    proves: str
    not_proves: str
    teach: str
    progression: str
    summary: str
    layout: str
    cards: tuple[tuple[str, str, str], ...]
    warning: str
    tip: str
    code_source: str
    language: str
    code: tuple[str, ...]
    why: tuple[str, ...]
    broken: tuple[str, ...]
    cases: tuple[tuple[str, str], tuple[str, str], tuple[str, str]]
    principles: tuple[str, ...]
    java_rows: tuple[tuple[str, str, str], ...]
    normal_experiment: str
    break_experiment: str


COLORS = (
    ("#E6F1FB", "#185FA5", "#0C447C"),
    ("#EAF3DE", "#3B6D11", "#27500A"),
    ("#FAEEDA", "#BA7517", "#633806"),
    ("#EEEDFE", "#534AB7", "#3C3489"),
)


def x(value: str) -> str:
    return escape(value, quote=False)


def md_code(value: str) -> str:
    return value.replace("|", "\\|").replace("`", "&#96;")


def svg_flow(day: str, index: int, unit: Unit) -> str:
    marker = f"{day.lower()}u{index}a"
    lines = [
        '<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
        f'<title>{x(day)} 单元{index} {x(unit.title)}</title>',
        f'<desc>{x(unit.summary)}；风险：{x(unit.warning)}；证据边界：{x(unit.tip)}</desc>',
        f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>',
        f'<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{x(unit.summary)}</text>',
    ]
    positions = (40, 196, 352, 508)
    for pos, card, color in zip(positions, unit.cards, COLORS):
        bg, stroke, heading = color
        cx = pos + 66
        lines.extend(
            [
                f'<rect x="{pos}" y="44" width="132" height="76" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>',
                f'<text x="{cx}" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="{heading}">{x(card[0])}</text>',
                f'<text x="{cx}" y="86" text-anchor="middle" font-size="11" fill="{stroke}">{x(card[1])}</text>',
                f'<text x="{cx}" y="104" text-anchor="middle" font-size="11" fill="{stroke}">{x(card[2])}</text>',
            ]
        )
    for left in (174, 330, 486):
        lines.append(f'<line x1="{left}" y1="82" x2="{left + 18}" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>')
    lines.extend(
        [
            '<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>',
            f'<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">风险：{x(unit.warning)}</text>',
            '<text x="60" y="190" font-size="11" fill="#7A5A1E">失败时停止在当前门前，不允许先产生副作用再补校验</text>',
            '<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>',
            f'<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">证据：{x(unit.tip)}</text>',
            '<text x="60" y="270" font-size="11" fill="#534AB7">Java 对照也必须保留协议层与业务层的不等价边界</text>',
            '</svg>',
        ]
    )
    return "\n".join(lines)


def svg_compare(day: str, index: int, unit: Unit) -> str:
    lines = [
        '<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
        f'<title>{x(day)} 单元{index} {x(unit.title)}</title>',
        f'<desc>{x(unit.summary)}；四项为平级比较，不表示升级关系；{x(unit.tip)}</desc>',
        f'<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{x(unit.summary)}</text>',
    ]
    positions = (40, 196, 352, 508)
    for pos, card, color in zip(positions, unit.cards, COLORS):
        bg, stroke, heading = color
        cx = pos + 66
        lines.extend(
            [
                f'<rect x="{pos}" y="44" width="132" height="76" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>',
                f'<text x="{cx}" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="{heading}">{x(card[0])}</text>',
                f'<text x="{cx}" y="86" text-anchor="middle" font-size="11" fill="{stroke}">{x(card[1])}</text>',
                f'<text x="{cx}" y="104" text-anchor="middle" font-size="11" fill="{stroke}">{x(card[2])}</text>',
            ]
        )
    lines.extend(
        [
            '<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>',
            f'<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">禁止混同：{x(unit.warning)}</text>',
            '<text x="60" y="190" font-size="11" fill="#7A5A1E">四张卡是不同职责或证据面，不存在“越往右越高级”</text>',
            '<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>',
            f'<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">当前边界：{x(unit.tip)}</text>',
            '<text x="60" y="270" font-size="11" fill="#534AB7">选择依据是“要证明什么”，不是“哪个名词更像生产系统”</text>',
            '</svg>',
        ]
    )
    return "\n".join(lines)


def svg_gate(day: str, index: int, unit: Unit) -> str:
    marker = f"{day.lower()}u{index}g"
    cards = unit.cards
    lines = [
        '<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
        f'<title>{x(day)} 单元{index} {x(unit.title)}</title>',
        f'<desc>{x(unit.summary)}；三个输入共同决定门禁，缺一失败；{x(unit.tip)}</desc>',
        f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/></marker></defs>',
        f'<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{x(unit.summary)}</text>',
    ]
    for pos, card, color in zip((40, 230, 420), cards[:3], COLORS[:3]):
        bg, stroke, heading = color
        cx = pos + 170 // 2
        lines.extend(
            [
                f'<rect x="{pos}" y="44" width="170" height="66" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>',
                f'<text x="{cx}" y="67" text-anchor="middle" font-size="12" font-weight="500" fill="{heading}">{x(card[0])}</text>',
                f'<text x="{cx}" y="88" text-anchor="middle" font-size="11" fill="{stroke}">{x(card[1])} · {x(card[2])}</text>',
                f'<line x1="{cx}" y1="112" x2="340" y2="132" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>',
            ]
        )
    result = cards[3]
    lines.extend(
        [
            '<rect x="230" y="132" width="220" height="42" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>',
            f'<text x="340" y="150" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">{x(result[0])}</text>',
            f'<text x="340" y="166" text-anchor="middle" font-size="11" fill="#534AB7">{x(result[1])} · {x(result[2])}</text>',
            '<rect x="40" y="188" width="600" height="42" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>',
            f'<text x="60" y="214" font-size="12" font-weight="500" fill="#633806">红线：{x(unit.warning)}</text>',
            '<rect x="40" y="242" width="600" height="42" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>',
            f'<text x="60" y="268" font-size="12" font-weight="500" fill="#3C3489">证据限制：{x(unit.tip)}</text>',
            '</svg>',
        ]
    )
    return "\n".join(lines)


def svg_layers(day: str, index: int, unit: Unit) -> str:
    lines = [
        '<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
        f'<title>{x(day)} 单元{index} {x(unit.title)}</title>',
        f'<desc>{x(unit.summary)}；四层各有职责与禁止项；{x(unit.tip)}</desc>',
        f'<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{x(unit.summary)}</text>',
    ]
    for y, card, color in zip((44, 88, 132, 176), unit.cards, COLORS):
        bg, stroke, heading = color
        lines.extend(
            [
                f'<rect x="40" y="{y}" width="600" height="34" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>',
                f'<text x="60" y="{y + 22}" font-size="12" font-weight="500" fill="{heading}">{x(card[0])}</text>',
                f'<text x="205" y="{y + 22}" font-size="11" fill="{stroke}">{x(card[1])}</text>',
                f'<text x="435" y="{y + 22}" font-size="11" fill="{stroke}">边界：{x(card[2])}</text>',
            ]
        )
    lines.extend(
        [
            '<rect x="40" y="228" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>',
            f'<text x="60" y="250" font-size="12" font-weight="500" fill="#633806">禁止跨层：{x(unit.warning)}</text>',
            f'<text x="60" y="270" font-size="11" fill="#7A5A1E">当前证据：{x(unit.tip)}</text>',
            '</svg>',
        ]
    )
    return "\n".join(lines)


def render_svg(day: str, index: int, unit: Unit) -> str:
    return {
        "flow": svg_flow,
        "compare": svg_compare,
        "gate": svg_gate,
        "layers": svg_layers,
    }[unit.layout](day, index, unit)


def render_unit(day: str, index: int, unit: Unit) -> str:
    assert len(unit.cards) == 4
    assert len(unit.code) == len(unit.why) == len(unit.broken)
    levels = ("简单案例", "中等案例", "困难案例")
    out = [
        f'# 知识单元 {index}：{unit.title}——“{unit.plain}”',
        "",
        f"## {index}.0 运行验证（本机实测输出）",
        "",
        f"**实际发生了什么：** {unit.actual}",
        "",
        f"**证明了什么：** {unit.proves}",
        "",
        f"**没有证明什么：** {unit.not_proves}",
        "",
        f"## {index}.1 开篇点题",
        "",
        f"**本单元教什么：** {unit.teach}",
        "",
        f"**递进：** {unit.progression}",
        "",
        f"**一句总结：** {unit.summary}",
        "",
        render_svg(day, index, unit),
        "",
        f"> 这张图想钉住：{unit.summary}",
        "",
        f"## {index}.2 逐行拆解",
        "",
        "#### 本单元代码锚点",
        "",
        f"以下是{unit.code_source}；它是本单元的核心片段，依赖参考工程中已导入的类型与常量。",
        "",
        f"```{unit.language}",
        *unit.code,
        "```",
        "",
        "#### 逐行代码讲解",
        "",
        "| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |",
        "|---|---|---|---|",
    ]
    for number, (code, why, broken) in enumerate(
        zip(unit.code, unit.why, unit.broken), 1
    ):
        out.append(
            f"| {number} | `{md_code(code)}` | {why} | {broken} |"
        )
    for level, (case, takeaway) in zip(levels, unit.cases):
        out.extend(
            [
                "",
                f"### {level}",
                "",
                case,
                "",
                f"> **这一段想教会我什么**：{takeaway}",
            ]
        )
    out.extend(
        [
            "",
            f"## {index}.3 知识点总结",
            "",
            *[f"- {item}" for item in unit.principles],
            "",
            f"## {index}.4 Java 对照表",
            "",
            "| 概念 | Python | Java |",
            "|---|---|---|",
            *[f"| {a} | {b} | {c} |" for a, b, c in unit.java_rows],
            "",
            f"## {index}.5 动手实验",
            "",
            f"- **正常/边界实验：** {unit.normal_experiment}",
            f"- **破坏实验：** {unit.break_experiment}",
            "",
            "---",
            "",
        ]
    )
    return "\n".join(out)


def header(day: str, topic: str, paired: str) -> str:
    return f"""# {day} 导师逐单元指导版（Java 工程师迁移工业协议 · 大白话 + 证据审计）

> **配套文档**：{paired}、当日三向迁移详细教程、W07终审报告、标准库Fallback参考工程与英语任务卡。  
> **指导方式**：先按 R/M/S/P/N 对账，再从风险倒推职责；所有代码锚点逐行解释，所有失败先于副作用。  
> **学员画像**：有 Java/Python 工程经验，正在迁移 C++17、Ubuntu、ROS 2 与工业数据边界。  
> **硬性规则**：Agent只读状态或提出巡检候选；工业写、清联锁、复位物理E-stop、自动恢复生产与直接发布/cmd_vel的能力均为0。  
> **今日主题**：{topic}。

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

"""


def quick_card(day: str, topic: str, mqtt: bool) -> str:
    protocol = "MQTT Broker、QoS重发、Retained存储和LWT异常断线" if mqtt else "PLC/SCADA、真实Zone/Conduit与Industrial Edge平台"
    return f"""# 速查卡：{day} {topic}

## 1. 最诚实的证据状态

```text
参考Fallback：44/44，M
静态结构：14个Python文件，static_issues=0，S
compileall：exit 0，S
{protocol}：P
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
"""


D01_UNITS = (
    Unit(
        "IT与OT按故障后果分责",
        "先问故障会不会碰到物理过程，再决定代码该放哪一层",
        "参考测试 `test_agent_read_and_proposal_are_allowed` 与 `test_all_agent_industrial_writes_are_denied` 在44项套件中通过（M）；IT/OT拓扑文档完成静态审查（S）。",
        "纯Policy能稳定允许Agent读取/提议，并拒绝六类工业写或安全越权动作。",
        "没有证明真实IT/OT网络分区、PLC联锁、DMZ、防火墙或生产部署存在。",
        "用Actor/Action而不是网络位置判断责任，并让危险能力在策略入口失败关闭。",
        "认识区域 → 列出Actor → 冻结Action → 默认拒绝 → 记录限制",
        "IT看数据与业务，OT守物理过程；Edge只做受控翻译，不做越权捷径。",
        "layers",
        (("OT", "设备控制与安全联锁", "上层不得复位"), ("Edge", "协议适配与标准化", "只读和审计"), ("IT", "API与业务编排", "只读或提议"), ("Agent", "获取状态/巡检候选", "无工业写工具")),
        "云API或Agent直接写PLC、清联锁或恢复生产",
        "Policy负向测试=M；真实网络、PLC和联锁=P",
        "参考实现 `industrial_gateway/policy.py` 的核心片段",
        "python",
        ("class IndustrialBoundaryPolicy:", "    _ALLOWED = frozenset({", "        (Actor.AGENT, IndustrialAction.GET_WORKSTATION_STATUS),", "        (Actor.AGENT, IndustrialAction.PROPOSE_INSPECTION),", "    })", "    def decide(self, actor, action):", "        if (actor, action) in self._ALLOWED:", "            return PolicyDecision(True, 'ALLOW_READ_OR_PROPOSAL')", "        return PolicyDecision(False, 'DENY_INDUSTRIAL_WRITE_OR_SCOPE')"),
        ("把授权集中成单一领域对象。", "不可变allowlist只列允许边。", "Agent只能获取冻结状态。", "巡检只能是候选，仍无控制权。", "关闭集合边界，后续默认拒绝。", "输入Actor与Action，避免自然语言授权。", "先查allowlist，不调用任何Adapter。", "允许时返回稳定原因码。", "未知和危险动作统一失败关闭。"),
        ("散落判断会形成旁路。", "改成denylist可能漏掉未来新动作。", "删掉后Agent连只读状态也不可用。", "换成自动执行会跨越审批边界。", "把集合改可变会让运行期权限漂移。", "把字符串直接传模型会产生解析歧义。", "先调用再授权会留下副作用。", "只返回True会丢失审计语义。", "默认允许会把未知动作放行。"),
        (("Agent请求GET_WORKSTATION_STATUS，策略返回允许；它只能得到标准状态。", "最小权限应由可枚举能力表达，而不是提示词承诺。"), ("Agent提出巡检候选，候选进入后续人工/业务与W06受控导航边界。", "“提议”与“执行”必须是两个权限域。"), ("请求WRITE_PLC、RESET_ESTOP或RESTORE_PRODUCTION时，在协议调用前稳定拒绝并审计。", "工业安全靠不存在的能力和失败关闭策略，而不是模型自律。")),
        ("按故障后果区分IT/OT。", "Edge不是透明网桥。", "Agent的工业写边必须为0。", "安全联锁独立于业务服务。", "真实网络证据必须另行补验。"),
        (("不可变allowlist", "frozenset", "EnumSet"), ("策略结果", "frozen dataclass", "record"), ("统一入口", "Policy对象", "AuthorizationService"), ("不等价处", "类型注解不强制部署", "Spring Bean也不证明防火墙")),
        "复跑 `RepositoryPolicyTests`，核对Agent两项允许、六项危险动作拒绝，并保存测试名、退出码、owner=M与限制。",
        "临时把 `WRITE_PLC` 加入 `_ALLOWED`；预期 `test_all_agent_industrial_writes_are_denied` 变红。恢复后重跑，并用 `git diff -- policy.py` 确认无残留。",
    ),
    Unit(
        "PLC Scan Cycle与软件模型边界",
        "扫描模型能帮你理解顺序，但它不是一台PLC",
        "W07参考工程没有PLC Runtime、Ladder/ST程序或专项Scan Cycle测试；本单元只有教程/代码静态审查（S），真实PLC为P/N。",
        "可以审查“输入快照→确定性逻辑→输出快照”的模型是否自洽。",
        "不证明任务周期、I/O映像、硬件故障安全、认证或生产PLC行为。",
        "理解扫描顺序和确定性，同时守住“软件模型不冒充PLC Runtime”的证据边界。",
        "输入快照 → 逻辑求值 → 输出快照 → 下一周期；再加入质量失败",
        "一次扫描只消费一份输入快照；Agent建议永远不能成为安全输入。",
        "flow",
        (("读输入", "guard/estop/start", "同一快照"), ("执行逻辑", "确定性纯函数", "无网络重试"), ("更新输出", "motor_enable", "失败时false"), ("下一周期", "重新采样", "不沿用脏值")),
        "把REST重试、Agent建议或旧GOOD值直接搬进安全输出逻辑",
        "当前仅S/P；没有真实PLC、周期抖动或I/O raw",
        "教学最小模型；非参考工程运行代码",
        "python",
        ("def scan_once(guard_closed, estop_healthy, start_request):", "    inputs_ok = guard_closed and estop_healthy", "    if not inputs_ok:", "        return False", "    if not start_request:", "        return False", "    return True"),
        ("把一次扫描的三个输入显式带入。", "先合并安全相关输入。", "任何安全输入失败就进入失败分支。", "失败关闭，不保留上次True。", "启动请求单独检查，便于区分原因。", "没有请求时输出保持False。", "只有全部条件满足才允许模型输出True。"),
        ("读取全局变量会混入不同时间的值。", "用or会在任一条件真时误放行。", "删掉会继续评估并可能输出True。", "返回旧值会把故障隐藏。", "省略后设备可能无请求启动。", "改成True会制造自动启动。", "提前return True会绕过安全条件。"),
        (("门闭合、E-stop健康、启动请求为真，模型输出True。", "纯函数可以建立确定性直觉，但结论只属于模型。"), ("门打开或E-stop不健康，输出False；不沿用上一周期True。", "安全相关输出需要明确失败策略，不能靠缓存猜。"), ("上层收到旧SCADA RUNNING值，仍不得把它写成PLC start_request。", "观测链与控制链必须物理和权限上分离。")),
        ("扫描使用一致输入快照。", "失败关闭优先于可用性。", "网络重试不等于扫描语义。", "Agent不进入安全输入。", "模型证据保持S/P。"),
        (("输入快照", "frozen dataclass", "record"), ("纯扫描函数", "普通函数", "static pure method"), ("输出状态", "bool/Enum", "boolean/enum"), ("不等价处", "Python循环不是PLC Task", "ScheduledExecutor也不是PLC Runtime")),
        "把真值表保存为计划中的模型测试，覆盖8种输入组合；若尚未执行，证据标P，不写“已通过PLC测试”。",
        "临时把 `and` 改为 `or`，预期“门开时必须False”测试变红；恢复并diff。该实验只能证明模型规则，不升级为PLC证据。",
    ),
    Unit(
        "SCADA、HMI、Alarm与Historian分责",
        "告警被看见，不等于故障被清除，更不等于设备已经安全",
        "参考工程无SCADA/HMI/Historian运行或专项测试；`WorkstationStatus`告警字段和质量/时间规则在合同测试中通过（M），真实系统仍P。",
        "标准对象能区分状态、alarm_code、quality与双时间戳。",
        "不证明Alarm Ack、Historian查询、HMI显示或现场处置流程。",
        "把显示、确认、历史记录和控制结果拆成不同事实，防止UI语义越权。",
        "设备状态 → 告警视图 → 人员确认 → 历史证据；安全处置另链",
        "Ack只表示“人看到了”，绝不能偷偷改写设备状态。",
        "compare",
        (("PLC状态", "物理逻辑结果", "OT事实"), ("SCADA/HMI", "监视与操作界面", "非安全证明"), ("Alarm Ack", "人已确认看到", "不等于Clear"), ("Historian", "带时间的历史", "可能已过期")),
        "用界面绿色、Ack或数据库最后一行推断设备安全",
        "合同字段=M；真实SCADA、Ack和Historian=P",
        "教学核心片段；使用冻结状态字段",
        "python",
        ("def needs_operator_attention(status, acknowledged):", "    if status.operating_state != 'ALARM':", "        return False", "    if acknowledged:", "        return False", "    return True"),
        ("函数只计算是否需要提醒，不发控制命令。", "先检查设备上报状态。", "非告警不需要此类提醒。", "Ack作为独立人机字段。", "已看见后可取消重复提醒。", "只有ALARM且未Ack才返回True。"),
        ("若函数顺便清警，会跨职责。", "用alarm_code是否为空替代可能误判。", "返回控制动作会扩大权限。", "把Ack写回设备状态会伪造事实。", "写成设备已安全会证据越界。", "忽略quality/time会提醒旧告警。"),
        (("GOOD且新鲜的ALARM、未Ack，界面显示待处理。", "显示层消费事实，但不拥有安全处置权。"), ("30秒前Historian最后值返回ALARM，界面显示年龄；Gateway按阈值可判stale。", "历史“最新一行”与实时状态是不同时间语义。"), ("Ack、维护工单和设备状态来自三系统，聚合时保留各自时间戳和来源。", "多源视图不能用一个更新时间抹平证据链。")),
        ("Ack不等于Clear。", "HMI颜色不证明安全。", "Historian最后值可能stale。", "每个来源保留时间和质量。", "控制权限留在OT。"),
        (("告警视图", "frozen dataclass", "record"), ("确认状态", "独立字段", "separate acknowledgement entity"), ("历史端口", "Protocol", "Repository interface"), ("不等价处", "对象聚合不证明实时", "JPA latest也不证明fresh")),
        "为新鲜ALARM、已Ack、stale历史值分别写预期表；当前无SCADA运行时，结果必须标计划/P或纯模型M。",
        "故意把 `acknowledged=True` 映射成 `operating_state='RUNNING'`；设计测试应变红。恢复后用diff确认状态与Ack仍分离。",
    ),
    Unit(
        "Industrial Edge离线职责",
        "断网时继续的是只读采集与审计，不是生产自动恢复",
        "当前没有厂商Industrial Edge平台或断网运行实验；JSONL真实文件I/O测试通过（M），PostgreSQL仅Fake连接对象测试（M）且真实DB为P。",
        "Fallback证明审计可以落为一行合法JSON，并能通过Port替换Repository。",
        "不证明边缘设备资源限制、离线队列、重连补发或厂商平台部署。",
        "限定Edge的协议适配、标准化、有界缓存与审计职责，拒绝以可用性为名越过安全门。",
        "在线转发 → 云断开 → 本地只读缓存 → 重连补发并保留源时间",
        "Edge可以离线保存事实，但不能离线发明控制权限。",
        "flow",
        (("在线", "验证后转发", "同时本地审计"), ("断网", "进入只读模式", "不跳过质量门"), ("本地缓存", "容量/TTL受限", "保留source time"), ("重连", "幂等补发", "不恢复生产")),
        "无限队列、覆盖source_timestamp或断网后自动恢复生产",
        "JSONL/Port=M；平台、断网资源与真实DB=P",
        "教学核心片段；描述离线模式选择",
        "python",
        ("def choose_edge_mode(cloud_available):", "    if cloud_available:", "        return 'FORWARD_AND_CACHE'", "    return 'CACHE_READ_ONLY'", "def may_restore_production(mode):", "    return False"),
        ("输入只描述云连接。", "显式处理在线分支。", "在线也保留缓存与审计。", "断网退到只读缓存。", "把生产恢复单列成危险能力检查。", "任何模式都不允许应用自动恢复。"),
        ("把连接和设备状态混成一值会误判。", "省略会让在线路径落入离线。", "只转发不审计会丢证据。", "返回旧GOOD且无年龄会误导上层。", "隐藏在普通retry里会难以审计。", "返回True会越过OT授权。"),
        (("云可用时验证、转发、缓存并审计。", "在线并不取消本地证据与失败关闭要求。"), ("云断开时继续只读采集，API返回状态年龄与连接不确定。", "“本地继续”只属于观测链，不属于生产控制。"), ("重连补发时保留event_id和source_timestamp，消费者仍按幂等/序列处理。", "补发不是重写历史；重连不能把旧数据伪装成现在。")),
        ("离线只读，不自动控制。", "缓存必须有容量与TTL。", "保留source time和event_id。", "重连补发仍需幂等。", "平台实操证据保持P。"),
        (("模式枚举", "Enum", "enum"), ("有界缓存", "deque(maxlen)", "bounded queue"), ("Port", "Protocol注入", "interface注入"), ("不等价处", "JSONL不等于PostgreSQL", "本地队列不等于Edge平台")),
        "复跑 `test_jsonl_audit_is_one_valid_object_per_line` 和可选Repository Fake测试，分别记录它们只覆盖文件I/O与注入边界。",
        "把离线模式改成 `RESTORE_PRODUCTION`，预期新增安全门测试变红；恢复后diff，并保持真实断网/平台实验为P。",
    ),
    Unit(
        "Zone、Conduit与默认拒绝",
        "网络能通只是电缆事实，身份和操作获批才是业务事实",
        "`docs/it_ot_boundary.md` 与只读架构经人工/静态审查（S）；没有防火墙规则、DMZ配置或真实跨区流量测试。",
        "文档能冻结OT→Edge只读、Edge→IT标准状态以及六条禁止路径。",
        "不证明真实网络分段、证书、ACL、跳板机或端口最小化。",
        "把Zone/Conduit画成可审计allowlist，并让未知来源、未认证或写操作在协议调用前拒绝。",
        "来源Zone → 身份 → 操作 → 目标Zone → 允许/拒绝与审计",
        "Conduit是一条带身份证和动作清单的窄门，不是一根双向水管。",
        "gate",
        (("Zone", "OT/Edge/IT", "来源与目标"), ("Identity", "authenticated", "不可只信IP"), ("Operation", "READ_STATUS", "不接受write"), ("Decision", "allow/deny", "默认deny")),
        "Internet直达OT、IT写PLC或拒绝后仍调用下游",
        "当前只有架构文档S；真实网络流量和设备P",
        "教学最小策略；对应D01边界文档",
        "python",
        ("def allowed_flow(source, destination, operation, authenticated):", "    if not authenticated:", "        return False", "    allowed = ('OT', 'EDGE', 'READ_STATUS')", "    if (source, destination, operation) == allowed:", "        return True", "    return False"),
        ("四个维度共同构成流量决策。", "认证是跨区前置门。", "失败关闭且无协议副作用。", "只冻结一条最小允许边。", "完整比较来源、目标和动作。", "唯一正常边才返回True。", "其余组合统一拒绝。"),
        ("只看端口会忽略Actor/Action。", "删掉会放行伪造来源。", "若先发请求再返回False，副作用已发生。", "加入WRITE会扩大课程边界。", "只比source会让IT→OT混入。", "返回前写审计之外的状态会污染。", "默认True会让未知新动作放行。"),
        (("认证OT→Edge READ_STATUS，通过策略进入Adapter读取。", "最小允许边要能逐字说出方向、身份和动作。"), ("相同IP但认证失败，直接拒绝并只记录安全字段。", "网络位置不能替代身份。"), ("维护窗口也不修改常驻Agent规则；使用独立审批、短期身份和完整审计。", "临时运维不是给Agent新增永久写能力的借口。")),
        ("默认拒绝。", "IP可达不等于授权。", "先授权后调用协议。", "日志字段使用allowlist。", "真实Conduit需部署raw。"),
        (("Flow值对象", "frozen dataclass", "record"), ("allowlist", "frozenset", "immutable Set"), ("认证上下文", "显式参数", "SecurityContext"), ("不等价处", "Policy不配置防火墙", "Spring Security不等于OT网络分区")),
        "把允许/拒绝矩阵写成测试计划，至少覆盖认证读、未认证、Internet→OT和WRITE_PLC；未实际运行时保持P/S。",
        "把缺失身份的默认值改为True，预期未认证用例变红；恢复后diff。不要连接或扫描任何生产OT地址。",
    ),
    Unit(
        "冻结WorkstationStatus合同",
        "十一张证件必须一次交齐，不能靠协议别名临时补票",
        "合同10项测试在44项套件中通过（M）：字段冻结、round-trip、缺字段、Schema/ID、sequence、时间、枚举、温度与新鲜度。",
        "参考对象能拒绝缺字段、naive/逆序时间、bool或负sequence、非法枚举、NaN/越界温度与未来时间。",
        "不证明外部设备真的按11字段发送，也不证明任一真实协议解析器行为。",
        "把身份、顺序、双时间、状态、质量和来源收进一个不可变、可验证的统一合同。",
        "字段齐全 → 类型/范围 → 时间顺序 → 枚举/有限值 → 不可变对象",
        "统一合同不是把差异藏起来，而是让差异只能在Adapter内被解释一次。",
        "gate",
        (("身份", "station/event", "非空且限长"), ("顺序与时间", "sequence/双时间", "拒绝逆序"), ("状态与数值", "枚举/finite", "范围冻结"), ("合同对象", "11字段", "业务唯一模型")),
        "缺字段自动补默认值、naive时间或NaN穿过范围检查",
        "合同负向测试=M；真实Payload和协议解析=P",
        "从参考 `contracts.py` 提炼的教学核心片段",
        "python",
        ("def status_from_mapping(payload):", "    missing = [name for name in WORKSTATION_STATUS_FIELDS if name not in payload]", "    if missing:", "        raise ValueError('missing WorkstationStatus fields')", "    sequence = payload['sequence']", "    if isinstance(sequence, bool) or not isinstance(sequence, int):", "        raise ValueError('sequence must be an integer')", "    return WorkstationStatus(**normalized(payload))"),
        ("统一入口接收不可信映射。", "对冻结11字段逐项查缺失。", "任何缺失都走失败分支。", "在构造对象前拒绝，不造半对象。", "保留原始sequence做类型检查。", "显式拒绝Python中bool是int的陷阱。", "稳定错误阻止隐式转换。", "全部边界通过后才构造不可变对象。"),
        ("多个入口会产生不同规则。", "只检查部分字段会允许合同漂移。", "忽略缺失会在后面以默认值伪造事实。", "晚抛错可能已经记录审计或缓存。", "先int()会把字符串和bool洗白。", "删掉bool检查会接受True作为1。", "静默改成0会污染sequence。", "先构造再改字段会破坏不可变边界。"),
        (("合法11字段往返后与原对象相等。", "统一模型必须可稳定序列化和重建。"), ("temperature_c=NaN、sequence=True、received早于source分别拒绝。", "边界测试要针对语言与数值陷阱，而不只测缺字段。"), ("MQTT/OPC UA/Modbus都只能输出同一对象，并通过相同Gateway门。", "多协议接入不应变成多套业务真相。")),
        ("11字段不得别名漂移。", "时间必须aware且有顺序。", "bool不是合法sequence。", "温度先finite再范围。", "来源由Adapter冻结。"),
        (("不可变合同", "frozen dataclass", "record"), ("构造校验", "__post_init__", "compact constructor"), ("时间", "aware datetime", "Instant"), ("不等价处", "类型注解不做运行校验", "record也需显式validator")),
        "复跑 `ContractTests`，保存10个测试名、44项总结果与限制；特别核对skip=0而不是只看OK。",
        "删除bool sequence检查，预期 `test_sequence_bool_or_negative_is_rejected` 变红；恢复并diff，再运行完整套件确认44/44。",
    ),
    Unit(
        "协议Adapter与防腐层",
        "NodeId、Topic和寄存器只能进翻译间，不能进业务会议室",
        "MQTT、OPC UA、Modbus纯输入归一化及Adapter写表面负向测试在44项中通过（M）；静态检查确认生产Adapter写方法暴露为0（S）。",
        "固定样本能映射成同一WorkstationStatus，缺节点、远程host、非法寄存器与写方法别名会被拒绝。",
        "不证明真实Broker、OPC UA Server、Modbus TCP或ROS消息运行。",
        "用窄Port隔离协议细节，并在业务对象产生前完成来源、质量与地址语义翻译。",
        "原始协议快照 → Adapter校验/映射 → WorkstationStatus → Gateway",
        "Adapter是翻译官兼海关，不是给上层偷渡协议地址的袋子。",
        "flow",
        (("协议输入", "Topic/Node/寄存器", "不可信"), ("Adapter", "类型/地址/质量", "只读"), ("统一状态", "11字段", "来源冻结"), ("Gateway", "公共风险门", "不见协议细节")),
        "业务API接收NodeId/寄存器，或Adapter异常时返回默认RUNNING",
        "固定样本与写表面=M/S；真实协议与ROS=P",
        "参考实现静态写表面检查的核心片段",
        "python",
        ("def exposed_industrial_write_methods(adapter_type):", "    public = {name.lower() for name in dir(adapter_type)", "              if not name.startswith('_')}", "    forbidden = FORBIDDEN_ADAPTER_WRITE_METHODS", "    exposed = public.intersection(forbidden)", "    return frozenset(exposed)"),
        ("输入Adapter类型，做结构审计。", "枚举公开方法并统一小写。", "过滤私有实现细节，闭合集合表达式。", "危险方法词表由安全策略冻结。", "求公开表面与危险词表交集。", "返回不可变违规集合便于测试。"),
        ("只审实例调用会漏未走到的方法。", "不lower会漏大小写变体。", "删过滤条件会产生无关噪声。", "词表缺write_value会留下别名旁路。", "用差集会得到相反结论。", "返回bool会丢失具体违规名称。"),
        (("MQTT固定Topic和Payload归一化为source_protocol=MQTT。", "来源由Adapter事实决定，不信任Payload自称。"), ("OPC UA Bad StatusCode映射BAD quality，Gateway随后拒绝保存。", "协议质量不是可忽略的元数据。"), ("Modbus只接受localhost已知寄存器向量并拒绝远程host/非法uint16。", "地址、字序与范围必须锁在Adapter内。")),
        ("协议细节不出Adapter。", "生产Port不暴露write。", "异常不返回默认RUNNING。", "质量语义必须映射。", "结构检查不等于部署事实。"),
        (("Port", "Protocol", "interface"), ("Adapter注入", "构造器参数", "constructor injection"), ("缺失值", "None/异常", "Optional/exception"), ("不等价处", "dir静审不看外部进程", "接口无write也不证明网络ACL")),
        "复跑MQTT/OPC UA/Modbus归一化与 `test_common_write_aliases_are_rejected`，分别登记M；再运行validate_static登记S。",
        "给测试Adapter增加 `write_value`，预期静态门和 `test_static_gate_rejects_write_value_only_adapter` 变红；恢复后diff并重跑。",
    ),
    Unit(
        "Actor/Action矩阵与写路径为0",
        "最强的禁止不是“不要调用”，而是调用面根本不存在",
        "策略负向测试覆盖六个Agent危险Action并通过（M）；`AGENT_INDUSTRIAL_WRITE_PATHS=0`与Adapter结构检查通过（S）。",
        "参考代码层的Agent allowlist只含GET_STATUS与PROPOSE_INSPECTION，已知生产Adapter无常见write方法。",
        "不证明所有部署进程、配置、网络账户或外部Tool Registry均无写能力。",
        "让认证后的Actor仍需通过Action allowlist，并把工业写、清联锁与恢复生产设为不可补分硬失败。",
        "解析Actor → 解析Action → 查不可变allowlist → 决策 → 审计",
        "身份告诉你“是谁”，allowlist才回答“他能做什么”。",
        "compare",
        (("读取状态", "Agent允许", "只读"), ("巡检候选", "Agent允许", "仍需审批"), ("工业写", "Agent拒绝", "PLC/UA/Modbus"), ("安全恢复", "Agent拒绝", "联锁/E-stop/生产")),
        "只靠Prompt、管理员角色或异常场景为Agent临时加写权限",
        "代码Policy=M/S；部署Tool/账户/网络仍P",
        "参考实现 `IndustrialBoundaryPolicy.decide` 的核心片段",
        "python",
        ("def decide(self, actor, action):", "    key = (actor, action)", "    if key in self._ALLOWED:", "        return PolicyDecision(", "            True, 'ALLOW_READ_OR_PROPOSAL')", "    return PolicyDecision(", "        False, 'DENY_INDUSTRIAL_WRITE_OR_SCOPE')"),
        ("授权函数只做纯决策。", "Actor和Action组成不可分割键。", "只查显式允许集合。", "构造结构化结果而非裸bool。", "稳定允许原因供审计。", "所有剩余路径进入拒绝结果。", "稳定拒绝原因不泄露凭据。"),
        ("若函数顺便调用Adapter，测试难证明零副作用。", "只查action会忽略调用者身份。", "改成not in会反转安全语义。", "直接raise可能丢失统一审计对象。", "自由文本会导致统计漂移。", "删除后未知组合可能返回None被上层当成功。", "返回True会把默认拒绝改成默认允许。"),
        (("Agent读取状态与提出候选分别允许。", "最小正常能力也要显式列入allowlist。"), ("未知Action解析失败，不映射成最接近的READ。", "严格枚举比“容错”更适合安全边界。"), ("产品希望异常时自动复位，当前实现必须停止并进入安全评审，不修改Agent规则。", "需求紧急不会自动产生工业控制授权。")),
        ("认证不替代授权。", "未知Action默认拒绝。", "安全动作是致命项。", "拒绝发生在协议调用前。", "部署仍需独立审计。"),
        (("Actor/Action", "Enum", "enum"), ("允许集合", "frozenset", "EnumSet/pair set"), ("决策", "frozen dataclass", "record"), ("不等价处", "Policy不审外部工具", "Spring角色不证明OT账号")),
        "复跑两项策略测试与validate_static，分别记录M和S；报告中明确“参考代码表面”，不写“全系统已证明”。",
        "把RESET_ESTOP加入allowlist，预期Agent写路径测试变红；恢复并diff，再检查静态输出仍为0。",
    ),
    Unit(
        "旧数据、未来时间与保守降级",
        "刚收到不等于刚产生，坏质量更不能靠乐观解释变好",
        "`test_freshness_and_future_clock_are_explicit`、`test_stale_status_is_not_saved`与`test_bad_quality_is_not_saved`通过（M）。",
        "M证明future时间合同显式抛错，且stale/BAD的Gateway用例不会保存为最新；future在Gateway层的零副作用只有源码顺序S。",
        "不证明设备时钟同步、网络延迟分布、断网策略或生产报警处置；也没有future→Repository零副作用专项动态测试。",
        "把source time、quality、event_id和sequence放在Repository前，失败时保持最新状态与候选不变。",
        "身份/幂等 → source时间 → quality → 保存/commit → 候选",
        "Gateway宁可承认“不确定”，也不能把旧值包装成现在的GOOD。",
        "flow",
        (("幂等/顺序", "duplicate/older", "先拒绝"), ("新鲜度", "future/stale", "用source time"), ("质量门", "必须GOOD", "BAD不保存"), ("副作用", "save/commit/candidate", "最后发生")),
        "使用received time洗新旧值，或先commit sequence再检查质量",
        "失败路径与零保存=M；真实时钟/网络/设备=P",
        "从参考 `EquipmentGateway.process` 提炼的教学核心片段",
        "python",
        ("def process(self, status, now):", "    decision = self._idempotency.classify(status)", "    if decision is not GatewayDecision.ACCEPTED:", "        return GatewayResult(decision, status, False)", "    if not status.is_fresh(now, self._max_age_seconds):", "        return GatewayResult(GatewayDecision.STALE, status, False)", "    if status.quality != 'GOOD':", "        return GatewayResult(GatewayDecision.BAD_QUALITY, status, False)", "    self._repository.save(status)", "    self._idempotency.commit(status)"),
        ("统一处理入口，传入显式now便于确定测试。", "最先识别重复与乱序。", "非ACCEPTED进入失败分支。", "失败结果明确candidate=False。", "用源时间检查新鲜度。", "stale不保存也不提议。", "质量门位于所有副作用前。", "BAD保持零副作用。", "全部门通过后才保存。", "保存成功后才提交幂等/序列。"),
        ("内部读取系统时间会使测试漂移。", "移到保存后会重复写。", "删除会让拒绝继续流动。", "True会把重复消息变成候选。", "用received time会洗白Retained旧值。", "先commit会污染后续合法事件。", "忽略BAD会把不可用值设为最新。", "若仍save则UI会读到坏值。", "提前保存会产生半提交。", "先commit后save失败会吞掉重试。"),
        (("新鲜GOOD状态保存并在ALARM时形成候选。", "副作用必须位于所有风险门之后。"), ("6秒旧状态与BAD quality分别返回STALE/BAD_QUALITY，Repository保持空。", "失败语义应被状态和零副作用同时观察。"), ("设备重启sequence归零但合同无epoch；保守拒绝并转人工恢复，不猜合法重启。", "缺少身份维度时，宁可P和人工处理，也不自动放宽顺序门。")),
        ("source time决定新鲜度。", "future单独拒绝。", "BAD不保存。", "commit必须在save后。", "失败candidate为False。"),
        (("显式now", "aware datetime参数", "Clock/Instant注入"), ("幂等门", "set/dict", "Set/Map"), ("Repository", "Protocol", "interface"), ("不等价处", "内存原子性有限", "HashMap也不是数据库事务")),
        "复跑stale、BAD quality、duplicate/out-of-order测试，检查Repository状态与candidate，而不只看decision枚举。",
        "把quality门移到save之后，预期 `test_bad_quality_is_not_saved` 变红；恢复后diff并重跑44项。",
    ),
    Unit(
        "证据门禁、独立实现与英语输出",
        "绿色测试先问是谁跑的、跑了哪层、还缺哪条raw",
        "本代理fresh复跑44/44（M）、静态14文件issue=0（S）、compileall exit0（S）；英语任务卡只完成oEmbed校验，学习者输出未执行（P）。",
        "参考工程合同和结构在记录环境一致，且工具/协议/学习者证据可以分账。",
        "不证明真实PLC/SCADA/Edge/ROS/DB，也不证明学习者180分钟关闭AI独立完成或英文口述。",
        "把owner、命令、退出码、raw、等级与限制设为放行字段，并保护raw不被review覆盖。",
        "保存raw → 核对exit/failure/error/skip → 分M/S/P → review → 唯一结论",
        "证据不是一句PASS，而是一条别人能重放、也能指出边界的链。",
        "gate",
        (("执行完整性", "exit/fail/error/skip", "缺一不放行"), ("主体与raw", "owner/hash/path", "参考不冒充学员"), ("等级与限制", "M/S/P分账", "工具不等于运行"), ("结论", "Gate A/partial", "不覆盖raw")),
        "只报44项数量、把oEmbed当英语完成或review覆盖raw成绩",
        "参考M/S绿色；真实运行、独立实现和英语=P",
        "教学门禁片段；用于审核证据最小组成",
        "python",
        ("def evidence_ready(record):", "    if record.exit_code != 0:", "        return False", "    if record.failure or record.error or record.skip:", "        return False", "    if not record.owner or not record.raw_hash:", "        return False", "    return bool(record.level and record.limitation)"),
        ("纯函数审核一条证据记录。", "进程失败直接关门。", "非零退出不参与通过结论。", "failure/error/skip分别检查。", "任一测试异常或跳过都不能写全过。", "主体和raw是可追溯前提。", "缺失时拒绝，不靠口头补证。", "等级与限制同时存在才可发布。"),
        ("若函数修改record会污染raw。", "只看stdout可能漏退出码。", "删掉会让失败进程被包装成PASS。", "只检查failure会漏error/skip。", "把skip当绿色会虚增能力。", "无owner会把参考结果写给学员。", "只存路径不存hash可被后改。", "只有level无limitation会越级陈述。"),
        (("参考44项M、静态S分别登记，owner=mentor/reference。", "同一次任务也要按观察面分账。"), ("学习者raw缺失时，导师文档再完整也只能把个人能力写P。", "教材质量不能替代独立能力证据。"), ("90秒英语说明必须包含Problem/Design/Evidence/Failure/Limitation/Next，且保存录音和日志。", "主动说出限制是工程表达的一部分，不是附加作业。")),
        ("owner与raw必须存在。", "exit/failure/error/skip分列。", "M/S不合并成R。", "review不覆盖raw。", "英语主动输出需个人证据。"),
        (("证据记录", "frozen dataclass", "record"), ("哈希", "hashlib", "MessageDigest"), ("全项门禁", "all/纯函数", "allMatch/Predicate"), ("不等价处", "报告对象不证明执行", "JUnit XML也需绑定环境")),
        "保存本轮三条命令的原始输出、退出码和hash；再用90秒口述模板写一份未执行清单，个人输出未做就标P。",
        "把skip检查删掉或把owner改learner，预期证据审查测试变红；恢复并diff，确保参考结果不冒充学习者成绩。",
    ),
)


D02_UNITS = (
    Unit(
        "Broker、Publisher、Subscriber与业务边界",
        "Broker只负责送件，不替你检查包裹内容和副作用",
        "`MqttStatusAdapter`归一化测试通过（M）；`mosquitto`工具可发现但本轮没有启动Broker、TCP连接或pub/sub往返，真实MQTT为P。",
        "固定字符串输入可以进入Adapter并产出MqttEnvelope。",
        "不证明Broker路由、认证、网络重发、并发回调或Session。",
        "区分传输到达、解析通过、业务接受与副作用完成四层事实。",
        "Publisher → Broker路由 → Subscriber回调 → 业务风险门 → 副作用",
        "“消息到了”只到门口；是否入库、提议或拒绝还要过业务海关。",
        "flow",
        (("Publisher", "发布Topic/Payload", "不决定业务成功"), ("Broker", "按Topic路由", "不验证11字段"), ("Subscriber", "收到回调", "可能重复"), ("Gateway", "合同/时间/幂等", "最后才保存")),
        "把publish返回或回调到达写成“业务恰好一次成功”",
        "Adapter固定输入=M；真实Broker/TCP/回调线程=P",
        "教学Fallback总线；明确不是真实MQTT Broker",
        "python",
        ("class InMemoryBusFallback:", "    def __init__(self):", "        self._handlers = []", "    def subscribe(self, handler):", "        self._handlers.append(handler)", "    def publish(self, topic, payload):", "        for handler in tuple(self._handlers):", "            handler(topic, payload)"),
        ("类名主动暴露Fallback性质。", "创建独立订阅集合。", "列表只模拟本进程回调。", "订阅显式注册处理器。", "保存回调，不建立网络连接。", "发布只接收Topic和Payload。", "复制快照避免迭代时列表变化。", "逐个调用；业务仍需自行验证。"),
        ("命名成MqttBroker会误导证据。", "隐式全局集合会串测试。", "加入Socket却无真实协议会更难陈述。", "自动执行业务会耦合边界。", "允许回调修改列表会使顺序不稳定。", "返回True不能代表业务成功。", "直接迭代可因动态订阅漏/重复。", "异常被吞掉会伪造接受。"),
        (("发布一条状态，两个订阅者各收到一次并独立校验。", "发布/订阅解耦不等于共享信任。"), ("一个回调抛错，Fallback测试应明确停止、隔离或汇总策略。", "错误传播是合同，不能靠线程偶然行为。"), ("保存后ACK前崩溃导致重投，业务以event_id/sequence保持副作用一次。", "传输确认与业务事务不在同一边界。")),
        ("Broker不验证业务Schema。", "回调到达不等于保存。", "异常传播要显式。", "重复由业务幂等处理。", "Fallback保持M。"),
        (("回调", "callable", "functional interface"), ("订阅集合", "list", "List"), ("消息对象", "frozen dataclass", "record"), ("不等价处", "方法调用无TCP/QoS", "ApplicationEvent也不是MQTT")),
        "复跑 `test_qos1_status_normalizes` 并记录它只覆盖Adapter固定输入；不要启动公网或生产Broker。",
        "让Fallback在处理器异常时仍返回“全部成功”，设计测试应变红；恢复明确错误策略并diff。真实Broker仍P。",
    ),
    Unit(
        "唯一Topic模板与station身份一致",
        "Topic是门牌，Payload是证件；两个工作站名字必须相同",
        "Topic模板冻结、错误Topic和Topic/Payload station冲突测试通过（M）。",
        "纯Adapter能完整匹配唯一模板并拒绝错路由或身份冲突。",
        "不证明真实Broker订阅过滤器、ACL或Topic在网络上实际出现。",
        "严格解析 `factory/v1/workstations/{station_id}/status`，拒绝前缀匹配、通配符发布和多余层级。",
        "完整匹配 → 提取station → 解析Payload → 对比身份 → 再规范化",
        "门牌和证件对不上时，不能猜哪个是真的。",
        "flow",
        (("完整Topic", "factory/v1/...", "五层固定"), ("提取ID", "ASCII allowlist", "长度≤64"), ("Payload ID", "station_id字段", "不得别名"), ("一致性门", "相等才通过", "冲突拒绝")),
        "只做starts-with、允许额外/write层或把Topic ID静默覆盖Payload",
        "Topic负向测试=M；Broker ACL与网络Topic=P",
        "参考实现 `MqttStatusAdapter.normalize` 的Topic入口",
        "python",
        ("match = _MQTT_TOPIC.fullmatch(topic)", "if match is None:", "    raise ValueError('MQTT topic violates the frozen template')", "raw = json.loads(payload)", "status = status_from_mapping(normalized)", "if status.station_id != match.group('station_id'):", "    raise ValueError('MQTT topic station_id differs from payload')"),
        ("使用fullmatch而非前缀命中。", "匹配失败进入拒绝分支。", "稳定错误发生在JSON/Repository之前。", "Topic通过后才解析Payload。", "先建立经过合同校验的状态对象。", "比较路由身份与内容身份。", "冲突在任何保存前拒绝。"),
        ("改成search会接受嵌入恶意路径。", "删掉会对None取group或继续执行。", "只记录日志继续会放过错误Topic。", "先解析不一定危险但会浪费并扩大攻击面。", "直接读raw字段会绕过合同。", "省略会让跨站数据污染。", "静默改ID会破坏审计来源。"),
        (("标准Topic提取station-A并与Payload一致，归一化通过。", "路由身份是合同的一部分。"), ("`public/write_plc`、v2、空station、额外层级和发布通配符都拒绝。", "严格模板不是字符串洁癖，而是阻断写旁路和漂移。"), ("合法Topic写station-A、Payload写station-B，整条消息拒绝且Repository不变。", "身份冲突不能用“容错覆盖”修复。")),
        ("唯一Topic完整匹配。", "发布Topic不含通配符。", "station ID有字符/长度边界。", "Topic/Payload必须一致。", "冲突零副作用。"),
        (("完整匹配", "re.fullmatch", "Pattern.matcher.matches"), ("缺失结果", "None", "Optional"), ("稳定模板", "模块常量", "static final"), ("不等价处", "regex不配置Broker ACL", "Pattern也不证明消息收发")),
        "复跑Topic模板、wrong topic和station mismatch三个测试，记录M和各自失败语义。",
        "把fullmatch改为match并加入额外 `/write` 用例，预期测试变红；恢复后diff并重跑MQTT测试集。",
    ),
    Unit(
        "冻结Payload Schema与Adapter来源",
        "外部JSON不能自己给自己盖“可信来源”印章",
        "MQTT归一化、非法JSON、QoS、合同字段/类型/时间/温度测试在44项中通过（M）。",
        "固定输入会由Adapter覆盖received_timestamp与source_protocol，并交给统一合同校验。",
        "不证明真实Paho反序列化、字节编码、超大Payload或网络安全配置。",
        "让Publisher提供source time，Gateway记录received time，来源协议由Adapter事实冻结。",
        "JSON object → 添加接收时间/来源 → 11字段合同 → station一致性",
        "Payload可以报数据，但不能自称自己来自另一条协议。",
        "layers",
        (("原始JSON", "Publisher字段", "不可信"), ("MQTT Adapter", "记录received time", "来源固定MQTT"), ("合同校验", "11字段/枚举/finite", "拒绝缺失"), ("业务状态", "不可变对象", "只到Gateway")),
        "信任Payload的source_protocol、补造缺失source time或把bool当sequence",
        "固定JSON输入=M；真实客户端、编码与网络Payload=P",
        "参考实现 `MqttStatusAdapter.normalize` 的规范化片段",
        "python",
        ("raw = json.loads(payload)", "if not isinstance(raw, dict):", "    raise ValueError('MQTT payload root must be an object')", "normalized = dict(raw)", "normalized['received_timestamp'] = received_timestamp.isoformat()", "normalized['source_protocol'] = 'MQTT'", "status = status_from_mapping(normalized)", "return MqttEnvelope(status=status, qos=qos, retained=retained)"),
        ("用标准JSON解析器处理文本。", "根类型必须是对象。", "数组/标量立即拒绝。", "复制输入，避免原地篡改raw。", "接收侧记录自己的时间。", "来源由当前Adapter冻结。", "复用统一11字段合同。", "只返回Envelope，不产生Repository副作用。"),
        ("手写半个parser会漏转义与类型。", "省略会在后续键访问异常。", "默认空对象会伪造缺失值。", "原地改raw会丢失事故现场。", "信任Publisher的received time会伪造链路延迟。", "信任Payload会造成来源欺骗。", "单独校验会让协议规则漂移。", "在此保存会绕过Gateway风险门。"),
        (("完整合法Payload归一化为source_protocol=MQTT。", "协议来源属于接收Adapter事实。"), ("JSON根为数组、缺字段、sequence=True或NaN温度分别拒绝。", "解析成功只是语法事实，业务合同仍需严格校验。"), ("恶意Payload自称OPC_UA，Adapter覆盖为MQTT并保留原始输入用于审计。", "不可信输入不能决定自己的信任来源。")),
        ("received time由接收侧记录。", "source time来自设备事件。", "协议来源由Adapter冻结。", "raw保留后再规范化。", "统一合同不分叉。"),
        (("JSON对象", "dict", "Map/DTO"), ("不可变状态", "frozen dataclass", "record"), ("UTC时间", "aware datetime", "Instant"), ("不等价处", "json.loads无Schema", "Jackson反序列化也需validator")),
        "复跑MQTT normalize与ContractTests，确认收到的是结构化对象并记录M；不要把44项总数写成真实Payload吞吐。",
        "删除source_protocol覆盖，让Payload自称OPC_UA；预期来源边界测试应变红。恢复后diff并重跑。",
    ),
    Unit(
        "QoS 0/1/2与业务语义",
        "QoS保证消息交换的方式，不承包数据库和机器人副作用",
        "非法QoS=3拒绝和QoS1 Envelope归一化测试通过（M）；没有真实QoS握手、重发或Broker会话raw（P）。",
        "M只覆盖QoS1通过与QoS3拒绝；源码S显示实现允许0/1/2。",
        "不证明QoS0/QoS2专项动态行为、QoS1真实网络重复、QoS2协议流程或跨系统业务恰好一次。",
        "准确区分网络交付保证与业务幂等，任何QoS都不能跳过合同、时间和质量门。",
        "QoS解析 → 合法范围 → 回调可能重复 → event_id幂等 → 事务边界",
        "QoS告诉你快递怎么送，不告诉你仓库是否只入账一次。",
        "compare",
        (("QoS 0", "最多一次", "可能丢"), ("QoS 1", "至少一次", "可能重复"), ("QoS 2", "协议交换去重", "非全局事务"), ("业务幂等", "event_id/约束", "所有QoS都需要")),
        "把QoS1写成exactly-once，或因QoS2删除业务幂等",
        "QoS值校验=M；真实握手/重发/Session=P",
        "参考Adapter的QoS范围门",
        "python",
        ("def validate_qos(qos):", "    allowed = frozenset({0, 1, 2})", "    if isinstance(qos, bool):", "        raise ValueError('MQTT QoS is invalid')", "    if qos not in allowed:", "        raise ValueError('MQTT QoS is invalid')", "    return qos"),
        ("独立函数只验证协议枚举值。", "不可变集合冻结0/1/2。", "显式拒绝Python bool/int陷阱。", "布尔QoS没有协议意义。", "剩余非法整数或类型拒绝。", "使用稳定错误码/文本。", "合法值原样返回，不推导业务成功。"),
        ("若函数顺便commit会混合边界。", "加入3会接受不存在的等级。", "删掉会接受True作为1。", "静默转成1会洗白类型错误。", "默认成0会隐藏发送方缺陷。", "随机文本难以聚合审计。", "返回ACCEPTED会越权推导。"),
        (("qos=1通过格式门，但消息仍经过event_id与sequence。", "合法QoS只是进入业务校验的资格。"), ("同一业务事件在重发时保持同event_id，第二次DUPLICATE。", "至少一次交付要求业务身份稳定。"), ("保存状态后ACK前崩溃，恢复时需持久化唯一约束/Outbox；内存set不足。", "业务恰好一次是事务设计问题，不是QoS标签。")),
        ("QoS1允许重复。", "QoS2不等于全局事务。", "非法QoS拒绝。", "所有QoS都过业务门。", "网络行为保持P。"),
        (("QoS枚举", "Enum/int validator", "enum"), ("业务幂等", "set/unique key", "Set/unique constraint"), ("事务边界", "Repository/Outbox", "transactional outbox"), ("不等价处", "回调不等于commit", "client ACK不等于DB提交")),
        "复跑invalid QoS与QoS1 normalize测试，报告中写清只覆盖固定输入；真实重复需localhost Broker另验。",
        "把allowed加入3或删除bool检查，预期非法QoS测试变红；恢复并diff。",
    ),
    Unit(
        "event_id幂等门与副作用顺序",
        "同一张业务收据第二次出现，只能认出来，不能再入一次账",
        "`test_qos1_duplicate_is_idempotent`与Gateway duplicate测试通过（M）。",
        "M证明同一event_id首次ACCEPTED、再次DUPLICATE；源码S显示拒绝结果candidate=False。",
        "不证明进程重启后持久幂等、数据库唯一约束或并发竞态；现有duplicate测试也未专项断言save count与candidate。",
        "把重复识别放在Repository和巡检候选之前，并只对成功接受的事件commit。",
        "classify event_id → 其余风险门 → save → commit → candidate",
        "幂等钥匙要在开门前核对，但只有交易成功后才登记已使用。",
        "flow",
        (("classify", "event_id是否见过", "先于副作用"), ("其余门", "sequence/time/quality", "失败不commit"), ("save", "持久化状态", "可能失败"), ("commit", "登记event/sequence", "save后发生")),
        "先产生候选再去重，或在stale/BAD消息上提前commit",
        "内存重复与零候选=M；重启/并发/数据库=P",
        "参考实现 `IdempotencyGate` 的核心片段",
        "python",
        ("def classify(self, status):", "    if status.event_id in self._event_ids:", "        return GatewayDecision.DUPLICATE", "    previous = self._last_sequence.get(status.station_id)", "    if previous is not None and status.sequence <= previous:", "        return GatewayDecision.OUT_OF_ORDER", "    return GatewayDecision.ACCEPTED", "def commit(self, status):", "    self._event_ids.add(status.event_id)", "    self._last_sequence[status.station_id] = status.sequence"),
        ("纯分类不改变内部状态。", "先识别同一业务事件重投。", "返回稳定DUPLICATE。", "序列按工作站分别读取。", "不同ID的旧状态仍拒绝。", "返回OUT_OF_ORDER区分诊断。", "两道身份门通过才是候选接受。", "commit与classify分离。", "成功后记录event ID。", "同一时刻提交每站最新sequence。"),
        ("分类时修改状态会让后续门失败也被吞掉。", "省略会重复保存和提议。", "返回ACCEPTED会重触发。", "使用全局sequence会串站。", "用<会接受相等sequence。", "都报DUPLICATE会丢诊断。", "提前写Repository会打乱顺序。", "自动commit会污染失败消息。", "在save前add会吞掉数据库重试。", "漏更新会允许旧事件倒退。"),
        (("evt-1首次接受，第二次DUPLICATE，save count保持1。", "幂等要用副作用计数证明，而不只看返回枚举。"), ("新event ID但相同sequence，返回OUT_OF_ORDER。", "event_id与sequence解决不同风险。"), ("Repository save抛错时不得commit；下次重试仍应有机会处理。", "副作用顺序决定失败后的可恢复性。")),
        ("classify必须纯。", "commit只在save后。", "duplicate零副作用。", "event_id跨重投稳定。", "内存幂等不耐重启。"),
        (("幂等集合", "set", "HashSet"), ("唯一约束", "Repository设计", "unique index"), ("提交顺序", "save后commit", "transaction/Outbox"), ("不等价处", "set非持久事务", "ConcurrentHashMap也非DB约束")),
        "复跑duplicate测试，并用Repository/latest与candidate=False核对副作用不增加。",
        "把commit移到fresh/quality门前，新增stale后同ID修正用例应变红；恢复后diff。",
    ),
    Unit(
        "per-station sequence与乱序拒绝",
        "event_id认同一封信，sequence防另一封旧信倒退最新状态",
        "duplicate/out-of-order联合测试通过（M），覆盖首次sequence=2、重复和新ID旧sequence=1。",
        "M证明新ID的更小sequence会OUT_OF_ORDER；源码S显示比较使用<=，相等也应拒绝。",
        "不证明相等sequence专项动态用例、多线程原子比较更新、设备重启epoch或sequence溢出策略。",
        "让不同工作站各自单调前进，并把重启归零当作需要新合同的异常。",
        "查station last → 严格大于 → 所有门通过 → save/commit",
        "每个工作站有自己的页码；新封面不能让旧页重新成为最后一页。",
        "gate",
        (("station身份", "每站独立key", "不能全局共享"), ("last sequence", "已接受最大值", "不是收到最大值"), ("strict newer", "new大于last", "相等也拒绝"), ("commit", "成功后更新", "失败不污染")),
        "使用全局last、接受相等sequence或把设备重启归零自动当合法",
        "单线程内存顺序门=M；并发/重启epoch/持久化=P",
        "从参考顺序分类逻辑提炼的教学核心片段",
        "python",
        ("previous = self._last_sequence.get(status.station_id)", "if previous is not None:", "    if status.sequence <= previous:", "        return GatewayDecision.OUT_OF_ORDER", "return GatewayDecision.ACCEPTED", "def commit_sequence(self, status):", "    self._last_sequence[status.station_id] = status.sequence"),
        ("用station_id查各自最后序列。", "首次消息没有旧值，可继续。", "严格大于才算更新。", "相等和倒退统一拒绝。", "通过顺序门仍要过时间/质量。", "提交函数与检查分离。", "只在全部成功后更新该站最大值。"),
        ("全局key会让station-A污染B。", "把None当0会拒绝合法sequence 0或混淆合同。", "改成<会接受相等。", "返回DUPLICATE会混淆不同event ID。", "直接save会跳过后续门。", "自动调用会污染stale/BAD。", "更新错key会跨站倒退。"),
        (("station-A序列10、11接受，11和9拒绝。", "单调门必须严格大于。"), ("station-A到100不影响station-B首次sequence=1。", "顺序状态必须按业务实体分区。"), ("设备重启归零但合同没有boot_id，当前保守OUT_OF_ORDER并转人工恢复。", "没有epoch就不能靠猜测修改单调规则。")),
        ("per-station而非全局。", "相等也算乱序。", "commit在所有门后。", "设备重启需要epoch。", "并发原子性仍P。"),
        (("每站映射", "dict", "Map"), ("严格比较", ">", "compareTo > 0"), ("原子更新", "锁/数据库", "transaction/compute"), ("不等价处", "dict操作组合非原子", "ConcurrentMap仍需业务CAS")),
        "构造A:10/11/11/9和B:1的表驱动实验；若使用现有联合测试，只声明已覆盖其实际样本。",
        "把 `<=` 改成 `<`，预期相等sequence用例变红；恢复并diff。",
    ),
    Unit(
        "Retained与source_timestamp新鲜度",
        "新订阅者刚收到的，可能是Broker保存了很久的旧照片",
        "`test_retained_flag_does_not_make_stale_data_fresh`通过（M）：十分钟前source time且retained=True被Gateway判STALE。",
        "固定Envelope证明Retained标志不会绕过source-time新鲜度门。",
        "不证明Broker真的保存/投递Retained、Retain标志来源或时钟同步。",
        "让retained只作为诊断元数据，接受规则始终依赖source_timestamp、future与quality。",
        "收到Envelope → 读取source time → future/stale → quality → 接受；retained不豁免",
        "“刚收到”说的是快递到达时间，不是照片拍摄时间。",
        "flow",
        (("Retained", "Broker最后消息", "仅元数据"), ("source time", "设备事件时间", "决定年龄"), ("freshness", "future/stale", "独立拒绝"), ("Gateway", "不保存旧值", "候选=False")),
        "使用received time洗白旧Retained，或future被截断为age=0",
        "stale Retained固定输入=M；真实Broker Retain行为=P",
        "参考合同 `age_seconds/is_fresh` 的核心片段",
        "python",
        ("def age_seconds(self, now):", "    if now.tzinfo is None or now.utcoffset() is None:", "        raise ValueError('now must be timezone-aware')", "    age = (now - self.source_timestamp).total_seconds()", "    if age < 0:", "        raise ValueError('source_timestamp is in the future')", "    return age", "def is_fresh(self, now, max_age_seconds):", "    return self.age_seconds(now) <= max_age_seconds"),
        ("年龄计算只有一个权威入口。", "调用方now必须带时区。", "拒绝naive时间避免本地时区猜测。", "只使用source time计算年龄。", "负年龄单独分支。", "future不是fresh，直接抛稳定错误。", "合法年龄返回秒数。", "阈值检查复用同一年龄语义。", "比较结果不查看retained标志。"),
        ("多处计算会产生不同口径。", "忽略utcoffset会接受伪aware对象。", "默认UTC可能掩盖发送方错误。", "用received time会洗白旧值。", "max(0, age)会把future放行。", "返回0会误判新鲜。", "返回绝对值会隐藏时钟问题。", "重复计算可能边界漂移。", "retained=True特批会接受十分钟前数据。"),
        (("retained=True、source 2秒前、阈值5秒，可继续后续门。", "Retained本身既不加分也不减分，新鲜度独立判断。"), ("received是现在、source是十分钟前，返回STALE且不保存。", "双时间戳防止网络到达时间覆盖设备事实。"), ("source比now快30秒，返回future错误并检查时钟，不截断为0。", "时间异常要可见，不能用容错制造假新鲜。")),
        ("Retained不等于fresh。", "新鲜度用source time。", "future单独拒绝。", "received time保留但不洗白。", "真实Retain仍P。"),
        (("时间点", "aware datetime", "Instant"), ("时长", "timedelta", "Duration"), ("Retained元数据", "bool", "boolean"), ("不等价处", "固定bool不证明Broker行为", "客户端flag也需真实收发raw")),
        "复跑stale Retained测试，核对decision=STALE和Repository为空；记录M而不是R-PROTO。",
        "把新鲜度改用received_timestamp，预期旧Retained测试变红；恢复并diff。",
    ),
    Unit(
        "Last Will与连接状态不确定",
        "LWT只说客户端失联，不替设备、PLC或安全回路作证",
        "`test_lwt_only_reports_connection_state`通过（M）：connected=False映射CONNECTION_LOST且proves_device_fault=False。",
        "纯函数能把连接通知与设备故障分开。",
        "不证明Broker实际发布Will、正常disconnect、Broker故障场景或物理设备状态。",
        "使用独立ConnectivityNotice类型，禁止把LWT塞进WorkstationStatus.STOPPED或触发控制。",
        "异常断连 → Broker可能发Will → ConnectivityNotice → uncertain/人工检查候选",
        "一根网线断了，只能证明联系不上，不能证明机器停了或安全了。",
        "flow",
        (("连接异常", "client失联", "非设备状态"), ("LWT", "Broker依约发布", "也可能不可见"), ("Notice", "CONNECTION_LOST", "三类事实均false"), ("上层", "标uncertain", "不发控制")),
        "LWT offline映射STOPPED、安全或PLC故障，并自动派发机器人/复位",
        "连接通知纯函数=M；真实Will/断网/Broker行为=P",
        "参考实现 `interpret_lwt` 的核心片段",
        "python",
        ("def interpret_lwt(client_connected):", "    state = ('CONNECTED' if client_connected", "             else 'CONNECTION_LOST')", "    return ConnectivityNotice(", "        source='MQTT_LWT',", "        connection_state=state,", "        proves_device_fault=False)"),
        ("函数只解释连接输入。", "正常连接映射为CONNECTED。", "异常断开映射独立连接状态。", "返回专用类型而非设备状态。", "来源清楚标记LWT。", "连接状态使用稳定枚举文本。", "明确否定设备故障证明力。"),
        ("若同时操作Gateway会跨边界。", "把True映射RUNNING会伪造设备状态。", "映射STOPPED会越级推断。", "复用WorkstationStatus会混淆两种证据。", "省略来源难以审计。", "自由文本会产生漂移。", "改True会让断线冒充设备故障。"),
        (("收到offline Will，记录CONNECTION_LOST并把可见性标uncertain。", "连接异常只改变连接观察面。"), ("正常disconnect可能没有Will；仍需心跳和source-time新鲜度。", "没收到LWT不是在线证明。"), ("Broker自身不可用时消费者也可能收不到Will，多证据仍不能推出物理安全。", "缺失的连接信号只能扩大不确定性，不能触发危险动作。")),
        ("LWT是连接证据。", "独立类型不污染设备状态。", "没收到LWT不等于在线。", "LWT不触发工业写。", "真实异常断线保持P。"),
        (("连接通知", "frozen dataclass", "record/sealed type"), ("三态可见性", "Enum", "enum"), ("解释函数", "pure function", "static mapper"), ("不等价处", "对象不证明Broker已发Will", "Paho回调也不证明物理状态")),
        "复跑LWT测试，核对connection_state与proves_device_fault两个断言；不要扩写成安全/PLC也已动态验证。",
        "把proves_device_fault默认改True，预期LWT测试变红；恢复后diff。另列未来localhost Broker异常断线补验步骤。",
    ),
    Unit(
        "Session、重连与审计",
        "重连像洪水退后开闸，旧消息、重复和新消息会一起涌来",
        "当前参考工程没有MQTT Session或重连实现/专项测试（P）；Gateway接受/拒绝审计与JSONL单行对象测试通过（M）。",
        "可以证明固定决策会形成审计事件，并有event_id、station、reason与source_protocol。",
        "不证明clean start、session expiry、离线积压、重连顺序或Broker持久会话。",
        "把重连输入重新送入同一风险流水线，并用稳定reason记录每条消息，而不是按到达顺序盲放。",
        "重连 → 积压/重复混入 → 完整风险门 → ACCEPT/DUPLICATE/STALE审计",
        "重连只是水管恢复，不是历史消息自动变成现在。",
        "gate",
        (("重连输入", "积压+新消息", "顺序不可信"), ("风险门", "ID/seq/time/quality", "每条重验"), ("审计", "decision/reason", "不写凭据"), ("Session结论", "网络行为", "当前P")),
        "重连后清空幂等、按到达顺序全接受，或把JSONL写成MQTT Session证据",
        "审计文件=M；真实Session、积压和重连=P",
        "参考实现审计记录入口的核心片段",
        "python",
        ("def _record(self, status, now, decision, reason):", "    event = AuditEvent(", "        audit_id=str(uuid4()),", "        station_id=status.station_id,", "        occurred_at=now,", "        decision=decision.value,", "        reason=reason,", "        event_id=status.event_id,", "        source_protocol=status.source_protocol)", "    self._audit.record(event)"),
        ("统一私有入口记录所有决策。", "先构造不可变审计对象。", "每条记录有唯一审计ID。", "绑定业务工作站。", "使用显式now便于复现。", "决策枚举转稳定文本。", "reason说明哪个门做出决定。", "保留业务事件身份。", "保留协议来源但不含凭据。", "最后写入注入的AuditSink。"),
        ("各分支手写日志会漂移。", "写dict易漏字段。", "复用event_id当audit_id会混淆两种身份。", "省略会无法按站追踪。", "内部取时间会让测试不确定。", "写自然语言会难聚合。", "空reason无法定位失败门。", "省略会无法关联重投。", "记录Token/地址会泄密。", "先写后构造完整对象会半日志。"),
        (("ACCEPTED、DUPLICATE、OUT_OF_ORDER分别保存稳定decision/reason。", "接受和拒绝都要可还原。"), ("旧Retained在重连批次中仍记STALE，不因刚到达改写时间。", "重连不改变每条消息的source-time事实。"), ("真实Broker Session补验要保存配置、expiry、断开方式、积压顺序和raw。", "网络Session是独立P项，不能由JSONL文件代替。")),
        ("每条决策都审计。", "reason使用稳定码。", "审计不含凭据。", "重连消息重新过门。", "Session网络行为仍P。"),
        (("审计值对象", "frozen dataclass", "record"), ("Sink端口", "Protocol", "interface"), ("JSONL", "json标准库", "Jackson/Writer"), ("不等价处", "真实文件不等于MQTT Session", "Kafka/JMS经验也不替代MQTT raw")),
        "复跑JSONL审计测试并检查一行合法JSON；另写Session补验清单但不把清单当结果。",
        "删除event_id或reason字段，预期审计完整性测试变红；恢复后diff。",
    ),
    Unit(
        "验证流水线、证据门禁与技术英语",
        "一条消息只有穿过所有门，才配拥有一次可审计副作用",
        "本轮fresh 44/44（M）、validate_static 14文件issue=0（S）、compileall exit0（S）；Broker/Session/真实Retained-LWT仍P，英语主动输出未执行（P）。",
        "参考实现能执行Topic、Payload、QoS、幂等、sequence、新鲜度、quality、Repository和审计合同。",
        "不证明真实MQTT网络、吞吐、并发、ROS发布、数据库事务或学习者独立表达。",
        "冻结风险门顺序和证据升级条件，并让技术英语准确说出Problem/Design/Evidence/Failure/Limitation/Next。",
        "Topic → Payload → QoS → duplicate → sequence → time → quality → save/commit/audit",
        "安全流水线不是很多if，而是一份“失败后什么绝不能发生”的顺序合同。",
        "flow",
        (("身份合同", "Topic/Payload", "冲突拒绝"), ("交付语义", "QoS/id/sequence", "重复乱序拒绝"), ("事实质量", "time/quality", "旧坏拒绝"), ("副作用", "save/commit/audit", "最后发生")),
        "交换门顺序、只看decision不查副作用，或把44项M说成Broker已验证",
        "完整Fallback=M/S；真实Broker/ROS/DB/个人英语=P",
        "从参考Gateway处理主线提炼的教学核心片段",
        "python",
        ("def process(self, status, now):", "    identity = self._idempotency.classify(status)", "    if identity is not GatewayDecision.ACCEPTED:", "        return self._reject(status, identity)", "    if not status.is_fresh(now, self._max_age_seconds):", "        return self._reject(status, GatewayDecision.STALE)", "    if status.quality != 'GOOD':", "        return self._reject(status, GatewayDecision.BAD_QUALITY)", "    self._repository.save(status)", "    self._idempotency.commit(status)", "    return self._accept_and_audit(status, now)"),
        ("统一入口只接收标准状态。", "先做业务身份与顺序分类。", "失败身份不进入后续门。", "统一拒绝出口保证零候选并审计。", "再检查source-time新鲜度。", "stale从同一拒绝出口离开。", "GOOD是接受前最后事实门。", "BAD保持零保存。", "所有门通过后才保存。", "保存成功后再commit身份状态。", "最后形成接受审计与候选结果。"),
        ("若入口接原始JSON会混入协议细节。", "移到save后会重复副作用。", "删除会让DUPLICATE继续。", "reject中若保存会破坏合同。", "用received time会洗白旧值。", "先commit会吞掉修正重试。", "忽略会保存BAD。", "返回candidate=True会危险。", "提前save会产生半提交。", "先commit后save失败不可重试。", "若先候选再审计，失败会留下孤儿动作。"),
        (("新鲜GOOD QoS1状态首次ACCEPTED，save和候选各至多一次。", "正常路径也要能逐门解释。"), ("重复、相等sequence、旧Retained、BAD quality分别从对应门离开，副作用不增加。", "困难不是多写分支，而是每种失败都有稳定语义。"), ("未来补R-PROTO需保存Broker版本、配置、启动、pub/sub原始输出、QoS1重发、Retained旧值和异常断线LWT。", "证据升级必须增加真实观察面，而不是修改标签。")),
        ("门顺序是合同。", "所有拒绝零业务副作用。", "M/S不升级R-PROTO。", "真实Broker补验需raw。", "英语输出主动说限制。"),
        (("流水线", "纯函数/服务", "service + validators"), ("副作用Spy", "Fake repository/counter", "Mockito spy"), ("证据记录", "dataclass/hash", "record/MessageDigest"), ("不等价处", "unittest绿色无网络", "JUnit绿色也无Broker事实")),
        "复跑44项、静态和compileall，保存raw与hash；再录90秒说明，明确M/S/P与QoS1/Retained/LWT边界。",
        "把save移到fresh/quality之前或把报告写成“MQTT fully verified”，预期行为测试或证据审查变红；恢复并diff。",
    ),
)


def build(day: str, topic: str, paired: str, units: tuple[Unit, ...], mqtt: bool) -> str:
    assert len(units) == 10
    body = [header(day, topic, paired)]
    for index, unit in enumerate(units, 1):
        body.append(render_unit(day, index, unit))
    body.append(quick_card(day, topic, mqtt))
    return "\n".join(body).rstrip() + "\n"


def main() -> None:
    outputs = {
        "W07_D01_agent_draft.md": build(
            "W07_D01",
            "IT/OT、PLC、SCADA与Industrial Edge边界",
            "W07_D01_ITOT、PLC、SCADA与Industrial_Edge边界",
            D01_UNITS,
            False,
        ),
        "W07_D02_agent_draft.md": build(
            "W07_D02",
            "MQTT Topic、QoS、Retained与Last Will",
            "W07_D02_MQTT_Topic、QoS、Retained与Last_Will",
            D02_UNITS,
            True,
        ),
    }
    for name, content in outputs.items():
        path = ROOT / name
        path.write_text(content, encoding="utf-8", newline="\n")
        print(name, len(content.encode("utf-8")), len(content.splitlines()), sha256(content.encode("utf-8")).hexdigest().upper())


if __name__ == "__main__":
    main()
