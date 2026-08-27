from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from xml.sax.saxutils import escape


OUT = Path("/mnt/c/Users/Administrator/.codex/visualizations/2026/08/10/019fea36-8d46-7153-a742-904d87b73cd1")


@dataclass(frozen=True)
class Unit:
    name: str
    plain: str
    actual: str
    proves: str
    not_proves: str
    progression: str
    summary: str
    code_lang: str
    code_note: str
    code: tuple[str, ...]
    explain: tuple[tuple[str, str], ...]
    simple: str
    simple_lesson: str
    medium: str
    medium_lesson: str
    hard: str
    hard_lesson: str
    principles: tuple[str, ...]
    java_rows: tuple[tuple[str, str, str], ...]
    normal_exp: str
    break_exp: str
    diagram_kind: str
    diagram_cards: tuple[tuple[str, str, str], ...]
    diagram_risk: str
    diagram_tip: str


COLORS = (
    ("#E6F1FB", "#185FA5", "#0C447C"),
    ("#EAF3DE", "#3B6D11", "#27500A"),
    ("#FAEEDA", "#BA7517", "#633806"),
    ("#EEEDFE", "#534AB7", "#3C3489"),
)


def sx(text: str) -> str:
    return escape(text, {'"': '&quot;'})


def svg_compare(prefix: str, title: str, cards, risk: str, tip: str) -> str:
    lines = [
        '<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
        f'<title>{sx(title)}</title>',
        f'<desc>{sx("平级比较：" + "、".join(c[0] for c in cards) + "；风险：" + risk)}</desc>',
        f'<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{sx(title)}</text>',
    ]
    xs = (40, 196, 352, 508)
    widths = (140, 140, 140, 132)
    for idx, card in enumerate(cards[:4]):
        bg, stroke, heading = COLORS[idx]
        x, width = xs[idx], widths[idx]
        cx = x + width // 2
        lines += [
            f'<rect x="{x}" y="44" width="{width}" height="76" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>',
            f'<text x="{cx}" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="{heading}">{sx(card[0])}</text>',
            f'<text x="{cx}" y="86" text-anchor="middle" font-size="11" fill="{stroke}">{sx(card[1])}</text>',
            f'<text x="{cx}" y="104" text-anchor="middle" font-size="11" fill="{stroke}">{sx(card[2])}</text>',
        ]
    lines += [
        '<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>',
        f'<text x="60" y="171" font-size="12" font-weight="500" fill="#633806">{sx(risk)}</text>',
        '<text x="60" y="191" font-size="11" fill="#7A5A1E">风险命中时失败关闭，原始证据与业务状态分开保存</text>',
        '<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>',
        f'<text x="60" y="251" font-size="12" font-weight="500" fill="#3C3489">{sx(tip)}</text>',
        '<text x="60" y="271" font-size="11" fill="#534AB7">比较不表示升级关系；每一格都要单独给出证据</text>',
        '</svg>',
    ]
    return "\n".join(lines)


def svg_flow(prefix: str, title: str, cards, risk: str, tip: str) -> str:
    marker = prefix + "a"
    lines = [
        '<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
        f'<title>{sx(title)}</title>',
        f'<desc>{sx("严格顺序：" + "到".join(c[0] for c in cards) + "；停止条件：" + risk)}</desc>',
        f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/></marker></defs>',
        f'<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{sx(title)}</text>',
    ]
    xs = (40, 196, 352, 508)
    widths = (132, 132, 132, 132)
    for idx, card in enumerate(cards[:4]):
        bg, stroke, heading = COLORS[idx]
        x, width, cx = xs[idx], widths[idx], xs[idx] + 66
        lines += [
            f'<rect x="{x}" y="44" width="{width}" height="78" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>',
            f'<text x="{cx}" y="67" text-anchor="middle" font-size="12" font-weight="500" fill="{heading}">{sx(card[0])}</text>',
            f'<text x="{cx}" y="88" text-anchor="middle" font-size="11" fill="{stroke}">{sx(card[1])}</text>',
            f'<text x="{cx}" y="106" text-anchor="middle" font-size="11" fill="{stroke}">{sx(card[2])}</text>',
        ]
        if idx < 3:
            lines.append(f'<line x1="{x+134}" y1="83" x2="{x+152}" y2="83" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>')
    lines += [
        '<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>',
        f'<text x="60" y="171" font-size="12" font-weight="500" fill="#633806">停止条件：{sx(risk)}</text>',
        '<text x="60" y="191" font-size="11" fill="#7A5A1E">前一道门失败时，不执行后续副作用，也不提交幂等状态</text>',
        '<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>',
        f'<text x="60" y="251" font-size="12" font-weight="500" fill="#3C3489">{sx(tip)}</text>',
        '<text x="60" y="271" font-size="11" fill="#534AB7">箭头只表示真实执行顺序，不能交换或跨层直达</text>',
        '</svg>',
    ]
    return "\n".join(lines)


def svg_layers(prefix: str, title: str, cards, risk: str, tip: str) -> str:
    lines = [
        '<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
        f'<title>{sx(title)}</title>',
        f'<desc>{sx("分层职责与隔离边界；禁止：" + risk)}</desc>',
        f'<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{sx(title)}</text>',
    ]
    ys = (44, 91, 138, 185)
    for idx, card in enumerate(cards[:4]):
        bg, stroke, heading = COLORS[idx]
        y = ys[idx]
        lines += [
            f'<rect x="40" y="{y}" width="600" height="38" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>',
            f'<text x="60" y="{y+24}" font-size="12" font-weight="500" fill="{heading}">{sx(card[0])}</text>',
            f'<text x="230" y="{y+24}" font-size="11" fill="{stroke}">{sx(card[1])}</text>',
            f'<text x="470" y="{y+24}" font-size="11" fill="{stroke}">{sx(card[2])}</text>',
        ]
    lines += [
        '<rect x="40" y="239" width="290" height="45" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>',
        f'<text x="55" y="258" font-size="11" font-weight="500" fill="#633806">禁止：{sx(risk)}</text>',
        '<text x="55" y="275" font-size="10" fill="#7A5A1E">跨层即旁路，失败时不降级为默认允许</text>',
        '<rect x="350" y="239" width="290" height="45" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>',
        f'<text x="365" y="258" font-size="11" font-weight="500" fill="#3C3489">{sx(tip)}</text>',
        '<text x="365" y="275" font-size="10" fill="#534AB7">每层只拥有自己的输入、输出和证据</text>',
        '</svg>',
    ]
    return "\n".join(lines)


def svg_decision(prefix: str, title: str, cards, risk: str, tip: str) -> str:
    lines = [
        '<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
        f'<title>{sx(title)}</title>',
        f'<desc>{sx("门禁分支；拒绝原因：" + risk)}</desc>',
        f'<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{sx(title)}</text>',
        '<rect x="250" y="44" width="180" height="60" rx="12" fill="#E6F1FB" stroke="#185FA5" stroke-width="0.5"/>',
        f'<text x="340" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="#0C447C">{sx(cards[0][0])}</text>',
        f'<text x="340" y="88" text-anchor="middle" font-size="11" fill="#185FA5">{sx(cards[0][1])}</text>',
        '<line x1="340" y1="105" x2="340" y2="124" stroke="#888780" stroke-width="1.5"/>',
    ]
    branch_x = (40, 250, 460)
    for idx, card in enumerate(cards[1:4]):
        bg, stroke, heading = COLORS[idx+1]
        x = branch_x[idx]
        lines += [
            f'<rect x="{x}" y="126" width="180" height="72" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>',
            f'<text x="{x+90}" y="149" text-anchor="middle" font-size="12" font-weight="500" fill="{heading}">{sx(card[0])}</text>',
            f'<text x="{x+90}" y="170" text-anchor="middle" font-size="11" fill="{stroke}">{sx(card[1])}</text>',
            f'<text x="{x+90}" y="187" text-anchor="middle" font-size="11" fill="{stroke}">{sx(card[2])}</text>',
        ]
    lines += [
        '<rect x="40" y="222" width="600" height="62" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>',
        f'<text x="60" y="244" font-size="12" font-weight="500" fill="#3C3489">风险：{sx(risk)}</text>',
        f'<text x="60" y="265" font-size="11" fill="#534AB7">{sx(tip)}</text>',
        '<text x="60" y="279" font-size="10" fill="#534AB7">拒绝分支只审计，不保存为 latest，也不触发候选动作</text>',
        '</svg>',
    ]
    return "\n".join(lines)


def make_svg(day: str, n: int, unit: Unit) -> str:
    prefix = f"w07{day.lower()}u{n}"
    title = f"W07 {day} 单元{n} {unit.name}"
    funcs = {
        "compare": svg_compare,
        "flow": svg_flow,
        "layers": svg_layers,
        "decision": svg_decision,
    }
    return funcs[unit.diagram_kind](prefix, title, unit.diagram_cards, unit.diagram_risk, unit.diagram_tip)


def md_cell(text: str) -> str:
    return text.replace("|", "&#124;").replace("\n", "<br>")


def render_unit(day: str, n: int, u: Unit) -> str:
    if len(u.code) != len(u.explain):
        raise ValueError(f"{day} unit {n}: code/explain mismatch")
    code = "\n".join(u.code)
    rows = []
    for idx, (why, broken) in enumerate(u.explain, 1):
        rows.append(f"| {idx} | `{md_cell(u.code[idx-1])}` | {md_cell(why)} | {md_cell(broken)} |")
    java = "\n".join(f"| {a} | {b} | {c} |" for a, b, c in u.java_rows)
    principles = "\n".join(f"- {x}" for x in u.principles)
    svg = make_svg(day, n, u)
    return f'''# 知识单元 {n}：{u.name}——“{u.plain}”

## {n}.0 运行验证（本机实测输出）

**实际发生了什么：** {u.actual}

**证明了什么：** {u.proves}

**没有证明什么：** {u.not_proves}

## {n}.1 开篇点题

**本单元教什么：** {u.summary}

**递进：** {u.progression}

**一句总结：** {u.plain}

{svg}

> 这张图想钉住：{u.diagram_tip}

## {n}.2 逐行拆解

#### 本单元代码锚点

> {u.code_note}

```{u.code_lang}
{code}
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---|---|---|---|
{chr(10).join(rows)}

### 简单案例

{u.simple}

> **这一段想教会我什么**：{u.simple_lesson}

### 中等案例

{u.medium}

> **这一段想教会我什么**：{u.medium_lesson}

### 困难案例

{u.hard}

> **这一段想教会我什么**：{u.hard_lesson}

## {n}.3 知识点总结

{principles}

## {n}.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
{java}

## {n}.5 动手实验

- **正常/边界实验：** {u.normal_exp} 同时保存命令、退出码、raw、证据主体与限制。
- **破坏实验：** {u.break_exp} 红灯用于证明“{u.diagram_risk}”不会被静默放行；恢复原实现后复跑同一测试，并用 diff 确认只撤销本次破坏。

---
'''


def render_document(day: str, title: str, paired: str, theme: str, units: tuple[Unit, ...], evidence_intro: str, evidence_rows: str, quick: str) -> str:
    if len(units) != 10:
        raise ValueError(f"{day}: expected 10 units")
    body = "\n".join(render_unit(day, i, u) for i, u in enumerate(units, 1))
    verdict = "参考实现的 D03 合同与静态边界为 M/S 绿色；真实 OPC UA 仍 P，因此 D03 与 Phase 3 保持 partial/P。"
    if day == "D04":
        verdict = "共享参考套件 44/44 与静态检查为 M/S 绿色，但尚未证明 D04 冻结门顺序和 Repository failure 闭环；D04 教学放行仍有 Gate A 缺口，ROS/PostgreSQL 运行门为 P，Phase 3 保持 partial/P。"
    return f'''# W07_{day} 导师逐单元指导版（Java 工程师迁移工业协议 · 大白话 + 实测对账）

> **配套文档**：{paired}  
> **指导方式**：证据先于结论；从工业风险倒推合同；每单元按简单→中等→困难递进，并用专属代码锚点、逐行讲解、Java 对照和破坏实验形成闭环。  
> **学员画像**：有 Java/Python 工程经验，正在迁移 C++17、Ubuntu、ROS 2 Jazzy、工业协议、六边形架构与可审计设备网关。  
> **硬性规则**：Agent 工业写路径为 0；生产 OPC UA/Modbus 只读；坏质量、过期、重复、乱序失败关闭；Fake/内存实现不冒充真实协议、ROS 或 PostgreSQL。  
> **今日主题**：{theme}

---

## 0. 本机实测情况说明（诚实声明，先看这里）

### 0.1 记录环境与证据主体

```text
环境：WSL2 Ubuntu 24.04
Python：3.12.3
记录时间：2026-08-10T22:10:05+08:00
工作目录：共享 W07 参考实现副本
证据主体：指导者对参考实现、工具与当前运行图的环境对账
```

> 该结果只证明参考实现在记录环境中可运行，不证明学习者能在关闭 AI 的条件下独立重建，也不证明真实协议 Server、ROS Topic、PostgreSQL Adapter 或生产 OT 已经运行。

### 0.2 fresh 命令

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p "test_*.py" -v
python3 scripts/validate_static.py
PYTHONPYCACHEPREFIX=/tmp/w07_d03d04_pycache python3 -m compileall -q industrial_gateway tests scripts
python3 -m pip show asyncua
source /opt/ros/jazzy/setup.bash
ros2 node list
ros2 topic list -t
psql --version
pg_isready -h localhost
```

### 0.3 fresh 结果与限制

{evidence_intro}

### 0.4 实测汇总

| 实验 | 对应单元 | 是否实测 | 结果与限制 |
|---|---:|---|---|
{evidence_rows}

### 0.5 当前裁决

参考实现 Gate A 的标准库合同与静态边界为 M/S 绿色；真实 OPC UA、W07 ROS Topic 和应用 PostgreSQL Adapter 仍需各自运行证据。结论必须保持 **Gate A=M/S，运行闭环=P，Phase 3=partial/P**。

---

{body}

{quick}
'''


# Unit datasets
D03_UNITS = (
    Unit(name="Address Space 与 Node 分类",plain="先认清节点是什么，再决定它能不能进入只读映射",actual="fresh 44 项标准库测试全部通过，但没有启动 OPC UA Server；Address Space 与 NodeClass 只有模型和源码审查。",proves="参考工程可把内存 Snapshot 交给只读 Adapter，固定 Node 映射可被合同处理（M/S）。",not_proves="真实 Object、Variable、Method、Reference 和 browse 均为 P。",progression="节点分类 → 可读 Variable → 固定映射 → 未知节点失败关闭",summary="把 Address Space 当作带类型边的图，将生产读取范围缩到审计过的 Variable。",code_lang="python",code_note="概念型核心片段，不代表真实 OPC UA browse。",code=("READABLE = frozenset({'Variable'})","def select_readable(nodes):","    selected = tuple(n for n in nodes if n.node_class in READABLE)","    if len(selected) != len(nodes):","        raise ValueError('non-variable node in read map')","    return selected"),explain=(("冻结生产可读类别，Method 不会混入。","任意字符串会让能力面漂移。"),("集中边界判断。","散落判断会产生旁路。"),("先构造无副作用候选。","边遍历边读取会留下部分副作用。"),("要求整表合法。","只返回子集会掩盖配置错。"),("稳定失败原因可测试。","静默忽略会丢证据。"),("完整通过才返回。","过早返回会漏查。")),simple="TemperatureC Variable 可入只读映射，Station Object 不当作温度。",simple_lesson="名称不是权限，NodeClass 才是第一道边界。",medium="五个字段来自固定 Variable 表，上层只见业务字段。",medium_lesson="协议图止于 Adapter。",hard="同名 BrowseName 的 Method 到来时按 NodeId 与 NodeClass 拒绝。",hard_lesson="配置漂移必须显式失败。",principles=("Address Space 是图。","Variable 与 Method 风险不同。","领域层不接触节点。","未知类型失败关闭。"),java_rows=(("NodeClass","Enum/frozenset","enum/EnumSet"),("Node","frozen dataclass","record"),("Reference","显式边","record edge"),("不等价处","内存模型不是 browse","Java 对象图也不是 Server")),normal_exp="构造 5 个 Variable，保存选择结果；只记 M。",break_exp="改一个为 Method，预期新负测变红；恢复、复跑并 diff。",diagram_kind="layers",diagram_cards=(("Address Space","Node与Reference","真实browse=P"),("NodeClass","Object/Variable/Method","先分类"),("Read Map","只收Variable","固定allowlist"),("Domain","11字段","不见NodeId")),diagram_risk="同名 BrowseName 被当成身份",diagram_tip="NodeId 定身份，NodeClass 定能力，领域层不看协议图"),
    Unit(name="NodeId、Namespace 与精确 allowlist",plain="格式像钥匙不代表它真的能开这扇门",actual="缺少固定 Node 的现有测试通过（M）；真实 namespace URI/index 解析未运行（P）。",proves="OPCUA_NODE_MAP 是精确成员映射，缺节点抛稳定错误。",not_proves="没有证明 Server 重启后的 index，也未读取 NamespaceArray。",progression="最小语法 → 精确 allowlist → 字段映射 → 漂移审计",summary="把 NodeId 的语法合法与授权合法拆成两道门。",code_lang="python",code_note="NodeId 授权核心，不是完整解析器。",code=("NODE_MAP = {'ns=2;s=Station.TemperatureC': 'temperature_c'}","def resolve_node(node_id: str) -> str:","    if not node_id.startswith('ns='):","        raise ValueError('invalid NodeId syntax')","    if node_id not in NODE_MAP:","        raise PermissionError('NodeId not allowlisted')","    return NODE_MAP[node_id]"),explain=(("冻结 NodeId 到字段关系。","动态拼接会扩大读取面。"),("函数只解析授权。","混入 read 会提前副作用。"),("先拒绝明显坏格式。","跳过会让错误不可诊断。"),("语法错误稳定可测。","返回空值会污染下游。"),("语法通过仍须精确成员。","前缀会放行 Reset。"),("授权失败独立审计。","默认映射会读错字段。"),("只返回业务字段。","返回 NodeId 会泄漏协议。")),simple="合法 NodeId 命中表并映射 temperature_c。",simple_lesson="允许来自精确成员，不来自外观。",medium="Station.Reset 语法对但不在表，必须拒绝。",medium_lesson="验证不能替代授权。",hard="部署时以 Namespace URI 解析本会话 index 并审计；当前保持 P。",hard_lesson="index 不是永久业务语义。",principles=("语法合法不等于授权。","不用前缀授权。","URI 与 index 分账。","未知 NodeId 不回退。"),java_rows=(("allowlist","dict/frozenset","Map.of/Set.of"),("值对象","frozen dataclass","record"),("拒绝","ValueError/PermissionError","IllegalArgumentException/SecurityException"),("不等价处","startswith非解析器","regex也不代表授权")),normal_exp="运行合法与未知 NodeId 两例，保存决策；记 M。",break_exp="改为前缀授权，预期未知节点测试变红；恢复并 diff。",diagram_kind="compare",diagram_cards=(("语法","ns与identifier","只说明形状"),("身份","精确NodeId","大小写敏感"),("授权","NODE_MAP命中","未知拒绝"),("业务字段","temperature_c","上层稳定")),diagram_risk="Station 前缀放行 Reset 或 Method",diagram_tip="先验格式，再验精确成员，最后映射业务字段"),
    Unit(name="DataValue、StatusCode 与三类时间",plain="一个看起来正常的数值，可能携带着明确的坏质量",actual="Good 与 BadNoCommunication 映射测试通过（M）。",proves="参考 Adapter 保留 StatusCode，source/received 时间进入合同。",not_proves="未见真实 DataValue/ServerTimestamp；所有非精确 Good 粗映射 BAD，未证明 Uncertain 细分。",progression="Value → StatusCode → source/server → received → 质量门",summary="保存值、质量和时间上下文，不只取裸值。",code_lang="python",code_note="忠实反映当前参考实现的粗粒度质量映射。",code=("def quality_from_status(status_code: str) -> str:","    if status_code == 'Good':","        return 'GOOD'","    return 'BAD'"),explain=(("翻译集中在 Adapter。","上层解析 SDK 会泄漏协议。"),("只有精确 Good 才提升。","模糊匹配会误判。"),("返回稳定领域值。","原始码会导致重复解释。"),("所有非 Good 保守落 BAD。","宣称已细分 Uncertain 会越级。")),simple="78.5℃+Good 映射 GOOD，仍需其余门。",simple_lesson="数值合理不能替代质量。",medium="40℃+BadNoCommunication 映射 BAD，只审计。",medium_lesson="坏质量可见但不可执行。",hard="UncertainLastUsableValue 当前也落 BAD；要细分先改合同补测试。",hard_lesson="目标语义与当前实现必须分账。",principles=("DataValue 不等于 Value。","当前非 Good 全落 BAD。","三类时间不互换。","真实同步仍 P。"),java_rows=(("时间","aware datetime","Instant"),("质量","string allowlist","enum"),("载体","frozen dataclass","record"),("不等价处","无Uncertain细分","enum也需映射测试")),normal_exp="复跑 Good/Bad 两测试并记录 M。",break_exp="把默认 BAD 改 GOOD，预期未知状态负测变红；恢复并 diff。",diagram_kind="compare",diagram_cards=(("Value","78.5","仅数值"),("StatusCode","Good或非Good","决定质量"),("Source/Server","设备与Server时间","真实值=P"),("Received","Gateway接收","链路观察")),diagram_risk="只取 value 或宣称已细分 Uncertain",diagram_tip="当前只证明 Good 与非 Good 二分，真实 DataValue 仍 P"),
    Unit(name="Read 快照到冻结 WorkstationStatus",plain="五个节点要么一起成为可信快照，要么一个也别装作完整",actual="缺 TemperatureC 节点测试会抛 missing OPC UA nodes；完整 Snapshot 可生成合同（M）。",proves="Adapter 先检查固定节点，再调用统一合同构造。",not_proves="未执行真实 Read Service、批量读取或多 Node 一致快照。",progression="完整性 → 固定映射 → 类型/枚举 → 冻结对象",summary="让 Read 协议细节止于 Adapter，并拒绝半快照。",code_lang="python",code_note="参考实现语义核心，省略固定字段展开。",code=("missing = [n for n in OPCUA_NODE_MAP if n not in snapshot.values]","if missing:","    raise ValueError(f'missing OPC UA nodes: {missing}')","mapped = {f: snapshot.values[n] for n, f in OPCUA_NODE_MAP.items()}","payload = {'schema_version': '1.0', **mapped, 'source_protocol': 'OPC_UA'}","return status_from_mapping(payload)"),explain=(("一次收集缺节点。","直接索引只报第一个 KeyError。"),("任一缺失都阻断。","部分通过会形成半快照。"),("构造前抛错，无保存副作用。","晚校验会留下无效对象。"),("NodeId 只存在 Adapter。","原始 map 穿透会绑协议。"),("来源由 Adapter 赋值。","信任输入会允许伪造。"),("复用统一合同校验。","直接返回 dict 会绕过规则。")),simple="五节点齐全且类型正确，输出 OPC_UA 的 11 字段。",simple_lesson="Adapter 输出业务合同，不输出协议对象。",medium="Sequence=True 被合同拒绝，不能默认 0。",medium_lesson="默认值会污染幂等状态。",hard="四节点 Good、一节点 Bad 的一致性未由当前单一 status_code 模型证明，列 P。",hard_lesson="测试没表达的协议细节不能想当然。",principles=("先完整再构造。","Adapter 拥有来源。","不填协议默认值。","多节点一致性需专门证据。"),java_rows=(("映射","Adapter纯函数","Mapper service"),("必填","membership","containsKey"),("输出","frozen dataclass","record"),("不等价处","dict可混类型","Map也需DTO校验")),normal_exp="运行完整与缺节点测试，保存两行 raw；标 M。",break_exp="删除 missing 分支并补默认 0，预期现有缺节点测试变红；恢复并 diff。",diagram_kind="flow",diagram_cards=(("Snapshot","5个固定Node","协议输入"),("完整性","缺1个拒绝","无半快照"),("合同校验","类型时间枚举","统一规则"),("Status","11字段冻结","上层只读")),diagram_risk="缺节点用 0 或空串补齐",diagram_tip="Read 成功不等于快照完整，完整也不等于可执行"),
    Unit(name="Subscription、MonitoredItem 与背压",plain="收到一次回调，不代表订阅一直在线，更不代表数据可以执行",actual="没有真实 Subscription/asyncua；只证明回调后重复乱序门的合同（M），订阅为 P。",proves="进入领域合同后的 duplicate/out-of-order 可拒绝。",not_proves="未证明 MonitoredItem、采样/发布间隔、队列溢出或重建。",progression="回调入队 → 有界背压 → 规范化 → 幂等 → 候选",summary="把协议回调当不可信输入，不在回调里做动作。",code_lang="python",code_note="回调只入有界队列；真实 SDK 尚未接入。",code=("async def on_data_change(queue, snapshot):","    if queue.full():","        raise RuntimeError('subscription queue full')","    await queue.put(snapshot)","    return 'ENQUEUED'"),explain=(("回调不持有动作能力。","回调导航会绕过门。"),("容量满显式可见。","无限队列有内存风险。"),("失败关闭并报警。","静默丢弃会漏状态。"),("只入队，后续统一校验。","回调写库会阻塞。"),("只表示接收。","返回 ACCEPTED 会冒充业务终态。")),simple="队列未满时入队并返回 ENQUEUED。",simple_lesson="接收与业务接受分账。",medium="重复 sequence 在 Gateway 标 DUPLICATE。",medium_lesson="传输不替代幂等。",hard="1000 条突发撞上容量 100，显式背压并暂停候选。",hard_lesson="背压是安全合同。",principles=("回调不直接动作。","队列有界可观测。","ENQUEUED非ACCEPTED。","真实订阅保持P。"),java_rows=(("回调","async callable","listener/Flow"),("队列","asyncio.Queue","BlockingQueue"),("背压","full分支","offer/reject"),("不等价处","事件循环","线程池另需策略")),normal_exp="用容量1队列入一条并断言 ENQUEUED；记 M。",break_exp="删 full 检查并放两条，预期背压测试变红；恢复并 diff。",diagram_kind="flow",diagram_cards=(("MonitoredItem","值变化通知","真实回调=P"),("有界队列","只入队","满时报警"),("Gateway门","时间幂等质量","M"),("候选","仅可信状态","非机器人命令")),diagram_risk="回调内直接写库或触发导航",diagram_tip="Subscription 负责通知，Gateway 负责判断"),
    Unit(name="断线、重连、首读与新鲜度",plain="重连只是门又打开了，不代表屋里的状态还是新的",actual="合同测试验证 5 秒 freshness 与未来时间拒绝（M）；没有真实 Session 断线、重连或首读日志（P）。",proves="is_fresh 使用 source_timestamp，边界和未来值可区分。",not_proves="未证明 Subscription 重建、重连缺口、首读顺序或缓存行为。",progression="连接丢失 → 状态过期 → Session恢复 → 先Read → 再Subscription",summary="把重连恢复写成严格顺序，让旧缓存随时间失效。",code_lang="python",code_note="可审计恢复计划，不执行真实 OPC UA。",code=("def reconnect_plan(session_restored: bool) -> tuple[str, ...]:","    if not session_restored:","        return ('MARK_STALE', 'RAISE_ALERT')","    return ('MARK_STALE', 'READ_CURRENT', 'VALIDATE', 'SUBSCRIBE')"),explain=(("输入只表达 Session 状态，函数保持纯净。","直接联网会让顺序难测。"),("未恢复时禁止读取订阅。","默认继续会复用缓存。"),("先标 stale 并告警。","空计划会掩盖故障。"),("恢复后先读、验、再订阅。","订阅在前可能让旧通知覆盖首读。")),simple="age=5秒通过，5.001秒 STALE。",simple_lesson="新鲜度是明确合同。",medium="断线20秒时 UI 显示旧值+STALE，候选=false。",medium_lesson="可见性与可执行性不同。",hard="旧 seq=11 先到、首读 seq=12 后到；旧通知拒绝，首读通过后才重订阅。",hard_lesson="恢复顺序要防旧通知争抢 latest。",principles=("基于source时间。","未来时间报错。","先Read后Subscribe。","真实恢复需R-PROTO。"),java_rows=(("时长","timedelta","Duration"),("恢复计划","tuple","immutable List"),("异步重建","async task","CompletableFuture"),("不等价处","计划不执行Session","Java链也不证明重连")),normal_exp="复跑 freshness/future 测试并手算边界；记录 M。",break_exp="改成 SUBSCRIBE→READ，预期顺序测试变红；恢复并 diff。",diagram_kind="flow",diagram_cards=(("断线","MARK_STALE","禁止候选"),("Session恢复","只表示通道","状态仍未知"),("READ_CURRENT","校验当前值","先于订阅"),("SUBSCRIBE","重建通知","继续监测")),diagram_risk="重连后直接复用缓存或先订阅",diagram_tip="连接恢复与数据恢复是两个阶段，首读不可省略"),
    Unit(name="类型、范围、质量与失败关闭",plain="未知值不是一个新功能，它首先是一个不可信输入",actual="测试覆盖 bool/负 sequence、naive 时间、时间倒置、非法枚举、-40/180 与 180.1；均为 M。",proves="WorkstationStatus 对类型、有限数、范围、枚举和时区做运行校验。",not_proves="未证明真实 SDK Variant、NaN/Inf 来自网络或所有 StatusCode。",progression="类型 → 有限数 → 边界 → 枚举 → quality门",summary="在持久化和候选前，把不可信 Variant 收敛成合同。",code_lang="python",code_note="温度边界核心，与参考合同一致。",code=("def validate_temperature(value: object) -> float:","    if isinstance(value, bool):","        raise ValueError('temperature bool denied')","    if not isinstance(value, (int, float)):","        raise ValueError('temperature type denied')","    number = float(value)","    if not math.isfinite(number) or not -40.0 <= number <= 180.0:","        raise ValueError('temperature range denied')","    return number"),explain=(("集中动态输入转换。","散落转换会有不同默认。"),("bool 是 int 子类，先排除。","删掉后 True 变 1。"),("稳定原因可审计。","静默转换会污染事实。"),("只收明确数字。","宽松 float 转换扩大输入。"),("类型错在转换前停止。","默认0会伪装低温。"),("统一为float后校验。","重复转换可能有副作用。"),("先有限数再闭区间。","NaN可绕过朴素比较。"),("保存前抛错。","钳制会修改事实。"),("只返回已验证值。","原对象会带入不可信类型。")),simple="-40与180通过，180.1拒绝。",simple_lesson="边界由测试冻结。",medium="非 Good 质量只审计，不形成候选。",medium_lesson="降级展示不等于执行权。",hard="sequence=True、temperature=NaN、state=MAINT 同时出现时全部拒绝且不保存。",hard_lesson="脏数据不能靠 UNKNOWN 掩盖。",principles=("先排除bool。","拒绝NaN/Inf。","枚举漂移不扩容。","失败无持久化副作用。"),java_rows=(("有限数","math.isfinite","Double.isFinite"),("bool/数字","显式排除","Boolean与Number分型"),("构造校验","__post_init__","compact constructor"),("不等价处","int无固定上限","long需溢出检查")),normal_exp="复跑合同边界测试，列出接受/拒绝值；只记 M。",break_exp="删 math.isfinite，新增 NaN 测试应变红；恢复并 diff。",diagram_kind="decision",diagram_cards=(("不可信Variant","类型值状态码","先不执行"),("通过","有限且在范围","进入合同"),("降级","非Good","只审计"),("拒绝","bool/NaN/未知枚举","无副作用")),diagram_risk="NaN 绕过上下界，bool 冒充数字",diagram_tip="类型、范围、质量是三道不同的门"),
    Unit(name="生产只读 Adapter 与 localhost 测试 Write",plain="最可靠的禁写方式，是生产对象根本没有写方法",actual="负测覆盖 write/set_value/write_value 别名与反例；localhost/远程/未知节点/越界测试通过（M/S）。",proves="当前类型公开 API 无这三个常见写别名；测试 Policy 只返回 Permit 并限主机、节点、范围。",not_proves="未执行真实 Write；别名集合不是全能力扫描，Policy 也没有 actor 参数，不能外推所有代理/网络写路径为0。",progression="生产类型无Write → 阳性反例 → localhost Permit → 网络写仍P",summary="把生产读取和教学写实验拆成不可互通的对象。",code_lang="python",code_note="参考安全面检查；不证明部署无其他旁路。",code=("FORBIDDEN = frozenset({'write', 'set_value', 'write_value'})","def exposed_write_methods(adapter_type: type[object]) -> frozenset[str]:","    public = {n.lower() for n in dir(adapter_type) if not n.startswith('_')}","    return frozenset(public & FORBIDDEN)","assert exposed_write_methods(ProductionOpcUaReadAdapter) == frozenset()"),explain=(("冻结三个常见别名。","集合不完整会漏别名。"),("检查公开能力且不调用。","动态调用会变危险实验。"),("包含继承方法。","只看__dict__会漏继承。"),("返回具体违规集合。","只返bool会丢方法名。"),("生产类型必须空集合。","删断言后检查不阻断。")),simple="Production Adapter 只有 normalize，违规集合空。",simple_lesson="能力缺席比提示词更可靠。",medium="只含 write_value 的反例被识别，证明检测器会报警。",medium_lesson="安全检查要有阳性反例。",hard="42.0 Permit 没有 actor 门且未真实写；必须写 M/P 与缺口。",hard_lesson="实际签名优先于教程愿望。",principles=("生产API只读。","静态门有阳性反例。","Permit不等于Write。","别名与actor缺口显式列出。"),java_rows=(("只读接口","normalize only","read-only interface"),("API审计","dir+集合","reflection/ArchUnit"),("Permit","frozen dataclass","record"),("不等价处","动态旁路仍需审查","接口不证明部署")),normal_exp="运行只读/Write 边界现有测试并保存名称；M/S。",break_exp="给生产 Adapter 加 write_value，现有负测和 static gate 应变红；撤销并 diff。",diagram_kind="layers",diagram_cards=(("Agent/Gateway","只读状态与提议","写路径常量=S"),("Production Adapter","normalize only","负测M"),("Test Policy","localhost+Node+range","仅Permit"),("OPC UA Server","真实写未运行","R-PROTO=P")),diagram_risk="把 Test Policy 注入 Gateway，或把三别名当全扫描",diagram_tip="生产读与教学写类型隔离，Permit 不能冒充真实 Write"),
    Unit(name="Session、SecureChannel、证书与审计",plain="通道加密只说明路上有人护送，不说明到站后什么都能做",actual="asyncua 未安装、opcua-client 不存在；无 Session/SecureChannel/证书握手，只有静态模型 S，运行 P。",proves="可冻结 endpoint、security policy、message mode 并规定秘密不落库。",not_proves="未验证证书链、信任列表、身份、续租、恢复或加密套件。",progression="Endpoint → SecureChannel → Session → 业务授权 → 脱敏审计",summary="区分传输安全、会话身份与业务权限，禁止自动降级。",code_lang="python",code_note="启动前静态策略门，不建立 SecureChannel。",code=("def validate_endpoint(endpoint: str, security_policy: str) -> None:","    host = urlparse(endpoint).hostname","    if host not in {'localhost', '127.0.0.1', '::1'} and security_policy == 'None':","        raise PermissionError('remote SecurityPolicy None denied')","    if not host:","        raise ValueError('endpoint host required')"),explain=(("集中校验配置。","运行中降级难审计。"),("URI解析而非contains。","localhost.evil可能欺骗。"),("None只限本地教学例外。","删条件会带到远程。"),("建连前失败关闭。","只警告继续会开放。"),("空主机独立拒绝。","当localhost会扩大例外。"),("稳定错误可测试。","SDK模糊错误归因太晚。")),simple="localhost 教学端可用 None，但仍标 P/M。",simple_lesson="教学例外要精确限定。",medium="remote+None 在建连前拒绝。",medium_lesson="安全降级不能自动重试。",hard="证书变更后由授权人员核对指纹，不能自动信任或记录私钥。",hard_lesson="认证、授权、秘密治理不同域。",principles=("Session非SecureChannel。","认证非授权。","未知证书不自动接受。","无握手raw即P。"),java_rows=(("配置","frozen dataclass","record"),("证书","外部secret store","KeyStore/KMS"),("审计","结构化dict","structured event"),("不等价处","配置校验不建通道","TLS Context也不授业务权")),normal_exp="测 localhost/None 与 remote/None；标 S/M。",break_exp="允许远程 None，负测应变红；恢复并确认日志无Secret。",diagram_kind="layers",diagram_cards=(("Endpoint","主机端口","先验配置"),("SecureChannel","消息安全","真实握手=P"),("Session","应用会话","不授写权"),("Policy/Audit","actor+action+原因","秘密不落盘")),diagram_risk="自动接受证书或远程降级 None",diagram_tip="加密、身份、授权、审计逐层给证据"),
    Unit(name="OPC UA 输入综合门与诚实验收",plain="合同跑绿以后，最重要的下一句是它还没有跑过真实协议",actual="fresh 44/44、failure/error/skip=0（M）；static 14 files/0 issues（S）；asyncua 与客户端缺失（P）。",proves="合同、内存归一化、缺节点、质量二分、只读API与Permit边界可复验。",not_proves="真实 Read/Subscription/Session/证书/Test Write 均未发生；生产连接为 N。",progression="环境对账 → 合同测试 → 静态边界 → 未证明项 → 最小补验",summary="把 D03 结论压缩为 M/S/P 三张账。",code_lang="python",code_note="证据级别是输入，不由 passed 自动升级。",code=("def d03_gate(tests_ok: bool, static_ok: bool, runtime: bool) -> str:","    if not tests_ok or not static_ok:","        return 'GATE_A_FAILED'","    if not runtime:","        return 'PARTIAL_P'","    return 'R_PROTO_READY'"),explain=(("三个观察面分开输入。","只传tests会默认外部为真。"),("合同或静态任一失败先阻断。","逻辑写错会单项补绿。"),("硬项红即离线失败。","分数补偿会掩盖。"),("外部运行缺失保持partial。","默认R会伪造Server。"),("PARTIAL保留已通过合同。","FAILED会混淆层次。"),("运行齐后才准备升级。","字符串本身仍不验raw。")),simple="44/44+static0但runtime=False，结果 PARTIAL_P。",simple_lesson="M/S 绿与 R-PROTO 缺失可并存。",medium="reference=M/S、learner无raw=P，分开写。",medium_lesson="参考可执行性不冒充个人能力。",hard="未来保存版本、Server/Client、Read、Subscription、白名单 Test Write、错误注入与退出码。",hard_lesson="升级靠 raw，不靠措辞。",principles=("44/44只证明Fallback。","static只证明静态面。","真实OPC UA保持P。","生产OT为N。","下一步是localhost闭环。"),java_rows=(("门禁","纯函数+Evidence","Predicate+enum"),("主体","owner字段","provenance record"),("运行证据","raw artifact","test artifact"),("不等价处","返回READY不验raw","enum也不验环境")),normal_exp="复跑44项、static、compileall，runtime填false。",break_exp="删除 runtime 门，预期门禁负测变红；恢复并确认 PARTIAL_P。",diagram_kind="decision",diagram_cards=(("D03 Gate","测试+静态+运行","分层输入"),("M","44/44","Fallback"),("S","14files/0issues","API边界"),("P","Server/Read/Sub","不得升级")),diagram_risk="用 44/44 宣称 OPC UA 已运行",diagram_tip="D03 最诚实结论是 Gate A 绿、真实协议仍 P"),
)
D04_UNITS = (
    Unit(name="Anti-corruption Layer 与协议隔离",plain="网关要吃掉协议差异，而不是把差异端给业务层",actual="44 项 Fallback 通过（M），静态 14 files/0 issues（S）；没有真实 MQTT/OPC UA 输入进入 W07 ROS。",proves="参考 Adapter 均输出 WorkstationStatus，领域模块不导入协议 SDK。",not_proves="未证明真实协议同时运行，也未扫描整个部署依赖图。",progression="Raw DTO → Protocol Adapter → Canonical Model → 输出 Port",summary="用反腐层让 Topic、NodeId、寄存器和 SDK 类型止于 Adapter。",code_lang="python",code_note="最小输入 Port；Fake 实现只证明架构形状。",code=("class StatusSource(Protocol):","    def read(self) -> WorkstationStatus: ...","def ingest(source: StatusSource) -> WorkstationStatus:","    status = source.read()","    return status"),explain=(("核心只依赖领域 Port。","直接依赖 SDK 会失去隔离。"),("Port 返回统一值对象。","返回 dict 会让协议字段穿透。"),("入口只接 Port，不接具体客户端。","硬编码 Adapter 会难以替换。"),("读取动作由 Adapter 完成。","核心拼 Topic/NodeId 会越层。"),("返回合同，不在此写库或发 ROS。","混入输出会难测失败。")),simple="Fake MQTT 与 Fake OPC UA 输出同一 11 字段结构。",simple_lesson="协议不同不应制造两套业务模型。",medium="NodeId 改名时只改 OPC UA Adapter 与契约测试。",medium_lesson="变化应被隔离在边界。",hard="未知 MAINT 状态不得穿透给 Agent 自行解释，必须拒绝 Schema drift。",hard_lesson="反腐层也负责拒绝未知语义。",principles=("SDK类型止于Adapter。","领域只依赖Port。","Adapter不做机器人动作。","协议变化不改核心。"),java_rows=(("输入Port","Protocol","interface"),("Adapter","具体class","final component"),("模型","frozen dataclass","record"),("不等价处","Protocol运行时较弱","interface也不扫描部署")),normal_exp="让两个 Fake Source 输出同一字段集合，保存 M。",break_exp="让 Fake Source 返回原始 dict，预期类型/边界测试变红；恢复并 diff。",diagram_kind="layers",diagram_cards=(("协议输入","Topic/NodeId/Register","真实输入=P"),("Adapter","解析与映射","吸收差异"),("Canonical","11字段冻结","统一语义"),("业务输出","Repository/ROS投影","不见协议")),diagram_risk="把 raw dict 或 SDK 对象交给 Agent",diagram_tip="变化止于 Adapter，业务只读统一合同"),
    Unit(name="冻结 11 字段 Canonical Model",plain="贯穿系统的合同必须像尺子，不能每个协议各刻一套刻度",actual="字段冻结测试与 round-trip 测试通过（M）；static 输出完整 11 字段（S）。",proves="字段名、schema=1.0、类型、时区、温度、枚举可由构造器执行。",not_proves="不证明外部消费者、ROS msg 或数据库表已同步部署。",progression="字段集合 → 构造不变量 → round-trip → Schema 演进拒绝",summary="冻结跨协议、Repository 与 ROS 投影共同使用的 11 字段。",code_lang="python",code_note="字段序列是自动审查锚点，顺序与名称均冻结。",code=("WORKSTATION_STATUS_FIELDS = (","    'schema_version', 'station_id', 'event_id', 'sequence',","    'source_timestamp', 'received_timestamp',","    'operating_state', 'alarm_code', 'temperature_c',","    'quality', 'source_protocol',",")"),explain=(("用不可变 tuple 冻结字段集合。","list 可被运行时追加。"),("身份与顺序字段显式列出。","漏 event_id 会失去幂等。"),("两类时间并列不可互换。","只留 received 会误判新鲜。"),("业务状态与测量值同属合同。","协议各自命名会漂移。"),("质量和来源必须存在。","缺质量会默认信任。"),("闭合 tuple，供 fields() 比对。","语法或边界缺失会阻断检查。")),simple="合法 station-A/evt-1/GOOD/MQTT round-trip 相等。",simple_lesson="构造即有效能缩小下游判断面。",medium="-40/180通过，180.1与 schema2.0拒绝。",medium_lesson="边界和版本都是合同。",hard="Payload 多出 node_id；raw reference 可另存哈希，但 canonical 不加别名。",hard_lesson="Schema 演进必须显式版本化。",principles=("字段名与顺序冻结。","构造即有效。","source/received分账。","额外协议字段不穿透。"),java_rows=(("模型","frozen dataclass","record"),("构造校验","__post_init__","compact constructor"),("反射字段","dataclasses.fields","RecordComponent"),("不等价处","类型注解不自动校验","record也需写不变量")),normal_exp="复跑字段冻结、round-trip、边界测试并列 M。",break_exp="将 source_timestamp 改 source_time，现有字段冻结测试应变红；恢复并 diff。",diagram_kind="compare",diagram_cards=(("身份","schema/station/event","谁与哪一版"),("顺序时间","sequence/source/received","何时与先后"),("设备语义","state/alarm/temp","发生什么"),("可信来源","quality/protocol","能否使用")),diagram_risk="按协议各建字段别名或偷偷加 NodeId",diagram_tip="11 字段是一把共同尺子，不是建议列表"),
    Unit(name="Adapter 输入 Port 与协议归一化",plain="来源是谁由 Adapter 盖章，不能让 Payload 自己填写",actual="MQTT/OPC UA/Modbus 内存归一化测试包含在 44 项中（M）；没有真实协议收发。",proves="source_protocol 由 Adapter 覆盖，MQTT station 可与 Topic 比对，OPC UA 用固定 Node 表。",not_proves="没有证明真实并发来源切换、SDK异常或网络重试。",progression="协议Raw → 边界校验 → Adapter盖章 → 同一WorkstationStatus",summary="让每种协议拥有专属输入 DTO，但共享唯一输出合同。",code_lang="python",code_note="核心片段：不信任 raw 自报的 source_protocol。",code=("def normalize_protocol(raw: dict[str, object], protocol: str) -> WorkstationStatus:","    if protocol not in {'MQTT', 'OPC_UA', 'MODBUS'}:","        raise ValueError('unsupported protocol')","    normalized = dict(raw)","    normalized['source_protocol'] = protocol","    return status_from_mapping(normalized)"),explain=(("输入 raw 与可信 Adapter 协议名分开。","从 raw 读来源会允许伪造。"),("只允许冻结协议集合。","未知协议自动接入会绕合同。"),("在构造前稳定拒绝。","默认 MQTT 会误归因。"),("复制避免修改调用者对象。","原地改会产生旁作用。"),("由 Adapter 覆盖来源。","setdefault 会保留攻击者值。"),("统一合同做最终校验。","直接返回 dict 会绕过不变量。")),simple="MQTT Adapter 输出 source_protocol=MQTT。",simple_lesson="来源是边界事实，不是 Payload 声明。",medium="Topic station-A 与 payload station-B 不一致，整单拒绝。",medium_lesson="两个身份来源冲突不能猜一个。",hard="MQTT 与 OPC UA 同时报告 station-A，仍共享 event/time/order/quality 门。",hard_lesson="来源切换不重置业务幂等。",principles=("原始DTO协议专属。","来源由Adapter赋值。","映射函数无输出副作用。","切换来源不绕门。"),java_rows=(("Raw DTO","typed dict/dataclass","protocol DTO/record"),("Mapper","纯函数","Mapper component"),("错误","ValueError","domain exception"),("不等价处","dict需运行校验","泛型Map也不安全")),normal_exp="用两个 Fake Adapter 归一化同一站点并比较字段集合；记 M。",break_exp="改为 setdefault 来源，传入 HTTP，预期来源伪造测试变红；恢复并 diff。",diagram_kind="flow",diagram_cards=(("Raw输入","MQTT或OPC UA","协议专属"),("边界校验","身份/Node/类型","失败关闭"),("Adapter盖章","source_protocol","不信Payload"),("Canonical","统一11字段","进入Gateway")),diagram_risk="信任 Payload 自报 source_protocol",diagram_tip="协议输入可不同，输出合同与门禁必须相同"),
    Unit(name="source/received 时间与 frozen freshness 顺序",plain="刚收到的消息也可能已经老了十分钟",actual="freshness 与 future 测试通过（M）；源码审查发现当前 Gateway 在 freshness 前先 classify 幂等，与 D04 冻结顺序不一致（S缺口）。",proves="is_fresh 基于 source 时间，5秒边界可测。",not_proves="44项绿色没有证明冻结的 Schema→freshness→idempotency→quality 顺序；该顺序需修复和负测。",progression="source/received 分离 → future拒绝 → age边界 → 顺序审计",summary="按 source 时间判断新鲜度，并把冻结门顺序做成可执行合同。",code_lang="python",code_note="目标顺序锚点；当前参考 process 次序与之有静态差异。",code=("FROZEN_GATE_ORDER = ('SCHEMA', 'FRESHNESS', 'IDEMPOTENCY', 'QUALITY')","def verify_gate_order(actual: tuple[str, ...]) -> None:","    if actual != FROZEN_GATE_ORDER:","        raise AssertionError(f'gate order drift: {actual}')"),explain=(("用 tuple 冻结执行顺序。","集合会丢失顺序语义。"),("审查器只比较序列。","靠人工读代码容易漏漂移。"),("必须完全相等。","只检查包含会允许换序。"),("漂移直接红灯并打印 actual。","警告不阻断会让错误继续。")),simple="age=5秒通过，5.001秒 STALE。",simple_lesson="边界必须固定。",medium="Retained 刚接收但 source 是十分钟前，仍 STALE。",medium_lesson="received新不代表source新。",hard="同一事件既 duplicate 又 stale；冻结顺序要求先给 STALE，但当前参考会先 DUPLICATE，需新增测试后修复。",hard_lesson="绿色数量不能替代语义顺序覆盖。",principles=("基于source而非received。","future明确报错。","顺序是合同。","当前次序缺口保持S/P。"),java_rows=(("时间","aware datetime","Instant"),("时长","timedelta","Duration"),("顺序常量","tuple","immutable List/enum list"),("不等价处","测试未覆盖顺序","Java filter链也可能换序")),normal_exp="复跑 freshness 边界，并用源码提取 actual gate order；分别记录 M 与 S。",break_exp="写 duplicate+stale 组合测试，当前应暴露顺序差异；修复前保留红/P，不弱化断言。",diagram_kind="flow",diagram_cards=(("Schema","构造时完成","M"),("Freshness","future与5秒","目标第2"),("Idempotency","event/sequence","目标第3"),("Quality","仅GOOD","最后输入门")),diagram_risk="当前实现先幂等后新鲜度，组合失败原因漂移",diagram_tip="门都存在还不够，执行顺序也必须被测试冻结"),
    Unit(name="event_id 幂等与 sequence 乱序门",plain="先判断能不能收，再在全部成功后盖已收章",actual="duplicate/out-of-order 现有测试通过（M）；内存 Gate 无多进程/并发证据。",proves="同 event 重复与同 station 不前进 sequence 会被拒绝；accepted 后才 commit。",not_proves="不证明跨实例唯一约束、并发原子性、持久化恢复或 event_id 作用域设计。",progression="classify → 其余门 → save → commit → accepted审计",summary="把 classify 与 commit 分开，失败状态不污染门。",code_lang="python",code_note="参考 IdempotencyGate 的核心语义。",code=("decision = gate.classify(status)","if decision is not GatewayDecision.ACCEPTED:","    return GatewayResult(decision, status, False)","repository.save(status)","gate.commit(status)","return GatewayResult(GatewayDecision.ACCEPTED, status, candidate)"),explain=(("先只读分类，不修改状态。","classify即commit会污染失败输入。"),("任何重复/乱序立即停止。","继续保存会重复触发。"),("拒绝结果candidate=false。","沿用旧candidate会误执行。"),("通过其余门后先保存。","先commit而save失败会挡住重试。"),("持久化成功才提交门。","删掉会允许重复。"),("最终返回accepted。","提前返回会把未保存写成成功。")),simple="evt1/seq1 首次 accepted，再来 DUPLICATE。",simple_lesson="QoS或重试不替代业务幂等。",medium="seq2 接受后，新event/seq1 为 OUT_OF_ORDER。",medium_lesson="event和sequence职责不同。",hard="Repository save 抛错时不应 commit；当前源码静态如此，但没有专门 failure test，动态结论保持 P。",hard_lesson="故障路径必须有专门测试，不能只靠读代码。",principles=("classify/commit分离。","sequence相等也不前进。","save成功后才commit。","内存门不等于并发事务。"),java_rows=(("event集合","set","HashSet"),("last sequence","dict","HashMap"),("提交","显式方法","transactional service"),("不等价处","单进程内存","多实例需DB约束")),normal_exp="复跑 duplicate/out-of-order 测试，保存决策序列。",break_exp="把 commit 移到 save 前，注入 FailingRepository；预期新测试证明同事件不可重试并变红，恢复后 diff。",diagram_kind="flow",diagram_cards=(("Classify","只读event/seq","无副作用"),("其余门","fresh+quality","拒绝不commit"),("Repository","save成功","失败可重试"),("Commit","更新event/seq","最后盖章")),diagram_risk="在 stale/BAD/save 失败前提前 commit",diagram_tip="幂等状态是成功结果，不是开始处理的标记"),
    Unit(name="quality、设备状态与 inspection candidate",plain="告警只是检查候选，不是机器人动作，更不是恢复生产命令",actual="BAD 不保存、告警只形成 candidate、正常态 candidate=false 的测试通过（M）。",proves="quality、operating_state、alarm_code 是不同维度；candidate 只是布尔业务结果。",not_proves="未证明真实设备告警、HITL、导航调度、安全 PLC 或生产恢复。",progression="quality门 → state/alarm解释 → candidate → Policy/HITL",summary="只有 fresh+GOOD 状态才讨论候选，候选仍无工业写和运动权限。",code_lang="python",code_note="候选纯函数，不执行导航或工业写。",code=("def inspection_candidate(status: WorkstationStatus) -> bool:","    if status.quality != 'GOOD':","        return False","    return status.operating_state == 'ALARM' or status.alarm_code != 'NONE'"),explain=(("输入是已规范化合同。","直接收 raw 会绕过校验。"),("质量先于业务告警。","BAD告警若继续会失败开放。"),("坏质量明确不候选。","返回None会让调用者自行猜。"),("只计算布尔，不发命令。","函数内导航会把候选冒充动作。")),simple="GOOD+ALARM+TEMP_HIGH 得到 candidate=true。",simple_lesson="候选是可检查事实，不是执行授权。",medium="BAD+ALARM 得到 false，但 BAD_QUALITY 审计可保留。",medium_lesson="严重告警也不能越过质量门。",hard="MQTT LWT=CONNECTION_LOST 进入连接事件流，不伪造设备 ALARM。",hard_lesson="连接状态、设备状态、数据质量必须分账。",principles=("GOOD才讨论候选。","LWT不是设备故障。","candidate不是command。","Agent工业写与cmd_vel均不得因此开放。"),java_rows=(("质量","string/Enum","enum"),("候选规则","纯函数","domain service"),("结果","bool/result","record/sealed result"),("不等价处","true不授权限","Java true也不触发安全动作")),normal_exp="复跑 alarm candidate 与 BAD/normal 测试，保存三种结果。",break_exp="删除 quality 门，BAD+ALARM 测试应变红；恢复并 diff。",diagram_kind="decision",diagram_cards=(("规范状态","fresh+字段合法","先过前门"),("候选","GOOD+告警","仅提议"),("非候选","GOOD+正常","正常读取"),("拒绝","BAD/STALE","只审计")),diagram_risk="把 BAD 告警当成更该自动执行",diagram_tip="质量决定能否相信，状态决定是否值得检查"),
    Unit(name="Repository Port 与内存实现",plain="仓库是可替换出口，不是让核心知道数据库品牌的借口",actual="accepted 状态保存/latest 测试通过（M）；InMemoryRepository 不是 PostgreSQL。",proves="核心依赖 StatusRepository Protocol，accepted 状态可保存和读回。",not_proves="没有真实驱动、事务、并发或 Repository failure 专门测试；失败后可重试仅有源码 S。",progression="Repository Port → 内存实现 → latest → 失败注入 → 真实 Adapter",summary="通过输出 Port 隔离持久化，并把内存证据与数据库证据分开。",code_lang="python",code_note="参考 Port 与内存 Adapter 的最小合同。",code=("class StatusRepository(Protocol):","    def save(self, status: WorkstationStatus) -> None: ...","    def latest(self, station_id: str) -> WorkstationStatus | None: ...","class InMemoryStatusRepository:","    def save(self, status): self._latest[status.station_id] = status","    def latest(self, station_id): return self._latest.get(station_id)"),explain=(("Port 位于核心。","核心导入psycopg会耦合基础设施。"),("save只接领域对象。","接raw会绕过合同。"),("latest缺失显式None。","默认对象会伪造状态。"),("内存实现只用于测试。","命名Postgres会越级。"),("按station覆盖latest。","用event作key会改变查询语义。"),("未知站点返回None。","KeyError会泄漏实现细节。")),simple="save station-A/evt1，再 latest 得到同值。",simple_lesson="Port 让核心可测，Fake身份必须诚实。",medium="同站新 accepted 覆盖 latest，但审计保留每次决策。",medium_lesson="最新状态与历史审计是两个职责。",hard="save 抛异常时不应 commit 或 ACCEPTED；当前无 dedicated test，必须先写红测。",hard_lesson="源码顺序是 S，不是故障行为 M。",principles=("核心定义Port。","Fake不冒充数据库。","latest与audit分离。","failure需专门负测。"),java_rows=(("Port","Protocol","interface"),("缺失","None","Optional"),("注入","构造参数","constructor DI"),("不等价处","内存无事务","HashMap也非数据库")),normal_exp="复跑 accepted save/latest 测试，标 InMemory=M。",break_exp="实现 FailingRepository 并写异常后无commit/无ACCEPTED测试；当前应先红，禁止删断言。",diagram_kind="layers",diagram_cards=(("Gateway核心","只依赖Port","无driver"),("StatusRepository","save/latest","领域接口"),("InMemory","确定性Fallback","M"),("PostgreSQL","可选Adapter","真实运行=P")),diagram_risk="用内存保存成功宣称 PostgreSQL 通过",diagram_tip="Port 可替换实现，但证据等级不会自动替换"),
    Unit(name="JSONL 审计与可选 PostgreSQL Adapter",plain="写出一条 SQL 不等于数据库已经可靠保存了一条事实",actual="JSONL 一行合法 JSON 测试通过（M）；Postgres 测试仅用 stub 检查 SQL 含 ON CONFLICT 且 commit 被调用（M）。psql 16.14 与端口可达，但无应用库写入查询。",proves="JSONL 审计形状和 DB-API 调用形状可测；真实 PostgreSQL 仍 P。",not_proves="未测真实表、权限、rollback、read mapping、事务原子性、并发冲突；Postgres latest 仍显式未实现。",progression="AuditEvent → JSONL → DB-API Port → stub形状 → 真实DB补验",summary="把审计与 Repository 分账，并限制 PostgreSQL 结论只到当前证据。",code_lang="python",code_note="参考 PostgreSQL save 的 SQL 形状；connection 在现有测试中是 stub。",code=("cursor = connection.cursor()","cursor.execute('INSERT ... ON CONFLICT (event_id) DO NOTHING', parameters)","connection.commit()","return 'SAVE_ATTEMPTED'"),explain=(("连接通过注入进入Adapter。","核心创建全局连接会难替换。"),("参数化SQL并保留event唯一约束。","字符串拼接会注入，缺冲突策略会重复。"),("显式commit形成调用边界。","漏commit可能不落库。"),("只返回尝试语义。","返回PERSISTED会在未检查影响行时撒谎。")),simple="JSONL 写一行并能 json.loads；证据 M。",simple_lesson="文件审计可复验，但不是数据库。",medium="stub 记录 ON CONFLICT 与 commits=1，只证明调用形状。",medium_lesson="测试替身能验证协作，不证明外部系统。",hard="真实 DB commit 失败应 rollback 且不commit幂等门；当前完全未测，保持 P。",hard_lesson="事务失败语义必须在真实或高保真集成层补验。",principles=("JSONL与DB分账。","参数化SQL。","stub只证明调用形状。","真实读写与rollback保持P。"),java_rows=(("JSONL","json.dumps+file","Jackson+Writer"),("DB Port","DB-API形状","JDBC adapter"),("事务","commit调用","Connection transaction"),("不等价处","stub无数据库语义","Mockito也不执行Postgres")),normal_exp="复跑 JSONL 与 stub Postgres 测试，分别写明 M 和限制。",break_exp="删 ON CONFLICT，现有 stub 测试应变红；恢复后再新增 rollback/read mapping 待办，不冒充已测。",diagram_kind="compare",diagram_cards=(("JSONL","一行一对象","M"),("DB-API Stub","SQL+commit调用","M"),("psql/端口","工具与服务可达","仅就绪"),("真实Adapter","写入+查询+回滚","P")),diagram_risk="把 stub commit 或 pg_isready 写成真实持久化",diagram_tip="外部工具就绪、调用形状和数据库行为是三层证据"),
    Unit(name="ROS 2 EquipmentStatus 纯投影与运行边界",plain="把字典投影成消息字段，不等于消息已经穿过 DDS",actual="纯投影字段集合测试通过（M/S）；当前 graph 只有 fake_robot 与 rosbag2_recorder，Topic 无 /industrial/workstation_status，W07 ROS 运行=P。",proves="RosEquipmentStatusProjection 保持 11 字段集合。",not_proves="未启动 W07 Publisher/Subscriber，未验证 QoS、类型、序列化、Domain 或 echo。",progression="accepted Status → 纯投影 → Publisher Adapter → DDS → Subscriber raw",summary="先验证无损投影，再用独立 R-ROS 证据验证真实发布订阅。",code_lang="python",code_note="参考纯投影；函数不导入 rclpy，也不发布。",code=("class RosEquipmentStatusProjection:","    @staticmethod","    def to_message_fields(status: WorkstationStatus) -> dict[str, object]:","        return status_to_dict(status)"),explain=(("独立类型表明这是映射职责。","塞进Gateway会混入运行依赖。"),("无实例状态，输入决定输出。","隐藏Publisher会制造副作用。"),("参数是冻结合同。","接raw会绕门。"),("一一转成序列化字段。","重命名会造成Schema漂移。")),simple="投影前后字段集合相等，记 M/S。",simple_lesson="纯投影只证明字段映射。",medium="Repository 正常但 ROS 不可用时要分层报告，不把协议接收改成失败。",medium_lesson="输出 Adapter 失败与输入证据分账。",hard="若发布 BAD/STALE 会误导消费者；设计只发布 accepted，拒绝决策走诊断审计。",hard_lesson="消息通道也需要语义边界。",principles=("投影无副作用。","字段一一对应。","纯函数非R-ROS。","当前graph无W07 Topic。"),java_rows=(("投影","pure function","Mapper"),("ROS主栈","未来rclpy/rclcpp","Java只做迁移对照"),("字段测试","unittest","JUnit"),("不等价处","dict非ROS msg","DTO也非DDS")),normal_exp="复跑 projection test，再执行 node/topic list 保存无 W07 Topic 的 raw。",break_exp="删 quality 字段，现有字段集合测试应变红；恢复并 diff。",diagram_kind="flow",diagram_cards=(("Accepted Status","11字段","M"),("纯投影","字段保持","M/S"),("ROS Publisher","未启动","P"),("DDS Subscriber","无echo/info","P")),diagram_risk="纯投影通过就标 R-ROS",diagram_tip="字段映射与 DDS 运行必须分开验收"),
    Unit(name="综合 Gateway、缺口门禁与诚实裁决",plain="绿色测试能证明很多，但没覆盖的顺序与故障仍然是红色空位",actual="fresh 44/44、static 0、compileall 0；同时源码审查发现门顺序漂移、Repository failure 无专门测试和 PERSIST_FAILED 审计。",proves="大部分 canonical、幂等、质量、内存Repository、JSONL、纯投影和Policy合同为 M/S。",not_proves="不能由44项推出冻结门顺序、Repository故障闭环、真实ROS或真实PostgreSQL；AGENT_INDUSTRIAL_WRITE_PATHS=0 是手写常量S，不是部署扫描。",progression="测试基线 → 语义缺口 → 硬门补测 → 运行证据 → partial/P",summary="用更严格的 D04 release gate 同时检查已有绿色和关键未覆盖项。",code_lang="python",code_note="教学 release gate；当前 order_ok 与 repo_failure_ok 应为 False。",code=("def d04_release(tests_ok, static_ok, order_ok, repo_failure_ok, ros_ok, postgres_ok):","    hard = (tests_ok, static_ok, order_ok, repo_failure_ok)","    if not all(hard):","        return 'GATE_A_GAPS'","    if not ros_ok or not postgres_ok:","        return 'PARTIAL_P'","    return 'RUNTIME_READY'"),explain=(("六个观察面显式传入。","一个passed会覆盖缺口。"),("合同硬项与运行项分组。","混为总分会补偿硬失败。"),("全部硬项才允许离线门。","any会制造假绿。"),("当前返回缺口而非强行通过。","忽略order/repo会背离题面。"),("运行任一缺失保持partial。","psql存在不能自动置真。"),("partial保留离线成果。","直接failed会丢层次。"),("全部真实raw齐才准备升级。","字符串仍需artifact校验。")),simple="tests/static真、order/repo假，结果 GATE_A_GAPS。",simple_lesson="测试全绿不等于所有题面风险被覆盖。",medium="修复两项后 ROS/Postgres 仍假，结果 PARTIAL_P。",medium_lesson="离线门与运行门分层。",hard="未来还要扫描部署能力、真实Topic与真实DB事务；常量0不得外推成系统能力0。",hard_lesson="安全结论的范围必须和扫描范围一致。",principles=("冻结顺序需自动测试。","Repository failure需专门测试。","常量0只是S。","ROS/Postgres各自P。","总状态保持partial/P。"),java_rows=(("硬门","all(tuple)","allMatch"),("证据","显式bool+owner","evidence record"),("缺口","稳定状态","sealed result"),("不等价处","bool不验raw","Predicate也不扫部署")),normal_exp="运行统一验证并把 order_ok/repo_failure_ok/ros_ok/postgres_ok 按事实填写，保存裁决。",break_exp="把 hard 检查改 any，预期 release gate 负测变红；恢复后确认当前不是 fully verified。",diagram_kind="decision",diagram_cards=(("D04 Release","合同+缺口+运行","分层门"),("M/S已有","44/44+static0","不覆盖全部"),("Gate A缺口","order+repo failure","先补红测"),("运行P","W07 ROS+真实DB","partial/P")),diagram_risk="用总测试数或手写常量掩盖未覆盖风险",diagram_tip="D04 的可信结论必须同时写绿色、缺口与运行 P"),
)
D03_EVIDENCE = '''- unittest：Ran 44 tests in 0.031s，failure=0、error=0、skip=0，进程 exit 0；这是标准库 Fake/Fallback，记 M。\n- static：python_files=14、agent_industrial_write_paths=0、static_issues=0、exit 0，记 S；其中写路径 0 是源码常量与有限 API 检查，不是部署扫描。\n- compileall：exit 0，记 S；只证明 Python 文件可编译。\n- asyncua：pip show 返回 Package not found；opcua-client 不存在。没有 localhost Server/Client、Read、Subscription、Session、证书或 Test Write raw，全部 P。\n- 生产 OPC UA/PLC 连接：本轮为 0，记 N。'''
D03_ROWS = '''| 全量标准库测试 | 1～10 | 是 | 44/44，failure/error/skip=0，exit 0；仅 M |\n| OPC UA Snapshot 归一化 | 2～8 | 是 | Good/Bad/缺节点/Permit 等内存测试，M |\n| 静态 API/写别名 | 8、10 | 是 | 14 files/0 issues；有限别名检查与常量，S |\n| compileall | 1～10 | 是 | exit 0；语法 S |\n| asyncua/OPC UA Client | 3～10 | 否 | 未安装/不存在，P |\n| Server Read/Subscription | 4～6、10 | 否 | 无真实 DataValue 与回调，P |\n| Session/SecureChannel/证书 | 9 | 否 | 无握手 raw，P |\n| 生产 OT | 8～10 | 否 | 不在本周范围，N |'''
D03_QUICK = '''# 速查卡：W07 D03 OPC UA 只读边界\n\n## 1. 最诚实的证据状态\n\n**Fallback=44/44 M；static=14/0 S；compileall=S；真实 OPC UA=P；生产 OT=N；总状态=partial/P。**\n\n## 2. 核心风险与实现映射\n\n| 风险 | 失败关闭实现 | 当前证据 |\n|---|---|---|\n| NodeId 漂移 | 精确 OPCUA_NODE_MAP | M/S |\n| 裸值丢质量 | 非 Good 粗映射 BAD | M |\n| 半快照 | 缺任一固定 Node 拒绝 | M |\n| 旧值复用 | source freshness | M；重连P |\n| 生产写能力 | 三别名负测+只读类型 | M/S；非全扫描 |\n\n## 3. 工程铁律\n\n1. NodeId 是身份，不是业务语义。\n2. Read 必须保留质量与时间。\n3. 回调只入队，不直接动作。\n4. 重连先 Read、校验，再 Subscription。\n5. 生产 Adapter 无 Write；测试 Permit 不等于网络写。\n\n## 4. 常见错误\n\n| 错误 | 正确处理 |\n|---|---|\n| 44/44 写 OPC UA 已运行 | 保持 M，真实协议写 P |\n| 非 Good 宣称已细分 Uncertain | 当前只证明粗映射 BAD |\n| Permit 写成 Write 成功 | 只记授权合同 M |\n| 三个方法别名写成系统写路径为0 | 限定为当前类型/API S |\n\n## 5. 关键命令\n\n~~~bash\nPYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p "test_*.py" -v\npython3 scripts/validate_static.py\npython3 -m pip show asyncua\n~~~\n\n## 6. 导师最后追问\n\n1. NodeId 语法合法为什么仍可能无权限？\n2. 当前 Uncertain 如何映射，证据是什么？\n3. 为什么重连后要先 Read？\n4. Permit 与 R-PROTO Write 差什么 raw？\n5. 三个写别名为什么不能证明部署无旁路？\n\n## 7. 本机实测对账\n\n| 项目 | 结果 | 等级 |\n|---|---|---|\n| unittest | 44/44，skip=0 | M |\n| static | 14 files/0 issues | S |\n| compileall | exit 0 | S |\n| asyncua/Client | 缺失 | P |\n\n## 8. 尚未证明\n\n真实 Address Space browse、NamespaceArray、DataValue/ServerTimestamp、多 Node 一致快照、Subscription 背压与重建、Session/SecureChannel、证书信任、localhost 受控 Test Write、任何生产 OT 行为，以及学习者关闭 AI 独立重建能力。'''
D04_EVIDENCE = '''- unittest：Ran 44 tests in 0.031s，failure=0、error=0、skip=0，exit 0，记 M。\n- static/compileall：14 files/0 issues 与 compileall exit 0，记 S。\n- 当前 ROS graph（2026-08-10T22:10:05+08:00）：节点仅 /industrial/fake_robot、/rosbag2_recorder；无 /industrial/workstation_status，W07 R-ROS=P。\n- PostgreSQL：psql 16.14，pg_isready 显示 localhost:5432 accepting connections；但无应用用户/库/表、Adapter真实写入、查询、rollback raw，保持 P。现有 Postgres 单测只用 stub 验 SQL 形状与 commit 调用，记 M。\n- 关键静态缺口：当前 Gateway 在 freshness 前先 classify 幂等；Repository failure 无 dedicated test/PERSIST_FAILED 审计；这些不能被 44 项总数补绿。'''
D04_ROWS = '''| 全量标准库测试 | 1～10 | 是 | 44/44，skip=0；Fallback M |\n| Canonical/Adapter/Gateway | 1～6 | 是 | 合同与内存行为 M |\n| Repository/JSONL | 7、8 | 是 | 内存与临时文件 M；非 PostgreSQL |\n| Postgres DB-API stub | 8 | 是 | SQL含ON CONFLICT且commit调用，M |\n| PostgreSQL真实Adapter | 7、8、10 | 否 | 工具/端口就绪，但应用写入查询仍P |\n| ROS纯投影 | 9 | 是 | 字段集合 M/S；非DDS |\n| W07 ROS Topic | 9、10 | 否 | 当前graph无对应Topic，P |\n| 冻结门顺序 | 4、5、10 | 静态发现差异 | 需红测与修复，S/P |\n| Repository failure闭环 | 5、7、10 | 否 | 无专门测试与显式失败审计，P |'''
D04_QUICK = '''# 速查卡：W07 D04 Equipment Gateway 到 ROS 与 Repository\n\n## 1. 最诚实的证据状态\n\n**44/44=M；static/compileall=S；InMemory/JSONL=M；Postgres stub=M；真实 PostgreSQL=P；ROS投影=M/S；W07 ROS Topic=P；门顺序与Repo failure仍有测试缺口。**\n\n## 2. 核心风险与实现映射\n\n| 风险 | 实现/缺口 | 证据 |\n|---|---|---|\n| 协议泄漏 | Adapter→Canonical | M/S |\n| 旧值进入业务 | source freshness | M；冻结顺序缺口S/P |\n| 重复乱序 | classify/commit | M；并发P |\n| 假持久化 | Port+证据分级 | 内存M/真实DB P |\n| 假 ROS | 纯投影与DDS分账 | M/S vs P |\n| 工业写旁路 | Policy负测+常量 | M/S；非部署扫描 |\n\n## 3. 工程铁律\n\n1. 协议细节止于 Adapter。\n2. 11 字段只维护一份。\n3. 冻结顺序必须由组合失败测试证明。\n4. save 成功后才 commit 幂等状态。\n5. JSONL、stub、pg_isready 均不能冒充真实 PostgreSQL。\n6. 纯投影不是 R-ROS。\n\n## 4. 常见错误\n\n| 错误 | 正确处理 |\n|---|---|\n| 44项绿就说顺序正确 | 增加 duplicate+stale 组合测试 |\n| stub commit 写数据库成功 | 只记协作形状 M |\n| pg_isready 写 Adapter 已验收 | 还需应用写入/查询/失败 raw |\n| 投影字段相等写 R-ROS | 要求 topic info/echo |\n\n## 5. 关键命令\n\n~~~bash\npython3 -m unittest discover -s tests -p "test_*.py" -v\npython3 scripts/validate_static.py\nsource /opt/ros/jazzy/setup.bash\nros2 node list\nros2 topic list -t\npsql --version\npg_isready -h localhost\n~~~\n\n## 6. 导师最后追问\n\n1. 当前 Gateway 的门顺序与冻结题面哪里不同？\n2. Repository 抛错后哪些状态不能改变？\n3. stub、端口就绪、真实 DB 各证明什么？\n4. 为什么 candidate 不能直接导航？\n5. 当前 graph 为什么不算 W07 R-ROS？\n\n## 7. 本机实测对账\n\n| 项目 | 结果 | 等级 |\n|---|---|---|\n| unittest | 44/44，skip=0 | M |\n| static/compileall | 14/0；exit0 | S |\n| JSONL/Postgres stub | 通过 | M |\n| psql/pg_isready | 16.14/accepting | 工具与服务就绪；Adapter=P |\n| W07 ROS Topic | 当前缺失 | P |\n\n## 8. 尚未证明\n\n冻结门顺序、Repository failure 动态闭环与 PERSIST_FAILED 审计、多实例幂等事务、真实 PostgreSQL 权限/写入/查询/rollback、真实 W07 ROS Publisher/Subscriber/QoS/DDS，以及部署级工业写能力扫描和学习者独立完成。'''
(OUT / "W07_D03_agent_draft.md").write_text(render_document("D03","OPC UA","W07 D03 主题文档、三向迁移教程、英语任务卡、终审报告、W07参考实现与 W06 D07 风格参考","OPC UA Node、Read、Subscription 与隔离的 localhost 测试 Write",D03_UNITS,D03_EVIDENCE,D03_ROWS,D03_QUICK),encoding="utf-8",newline="\n")
(OUT / "W07_D04_agent_draft.md").write_text(render_document("D04","Equipment Gateway","W07 D04 主题文档、三向迁移教程、英语任务卡、终审报告、W07参考实现与 W06 D07 风格参考","Equipment Gateway、Canonical WorkstationStatus、Repository Port 与 ROS 纯投影",D04_UNITS,D04_EVIDENCE,D04_ROWS,D04_QUICK),encoding="utf-8",newline="\n")
print("generated", len(D03_UNITS), len(D04_UNITS))
