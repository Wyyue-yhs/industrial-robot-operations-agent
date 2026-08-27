from __future__ import annotations

from html import escape
from pathlib import Path


OUT = Path("/mnt/c/Users/Administrator/.codex/visualizations/2026/08/10/019fea36-8d46-7153-a742-904d87b73cd1/W07_D07_agent_draft.md")

COLORS = (
    ("#E6F1FB", "#185FA5", "#0C447C"),
    ("#EAF3DE", "#3B6D11", "#27500A"),
    ("#FAEEDA", "#BA7517", "#633806"),
    ("#EEEDFE", "#534AB7", "#3C3489"),
)


def sx(value: str) -> str:
    return escape(value, quote=False)


def table_code(value: str) -> str:
    return value.replace("|", "&#124;")


def svg_compare(number: int, title: str, desc: str, cards: list[tuple[str, str, str]], warning: str, tip: str) -> str:
    lines = [
        '<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
        f'<title>{sx(title)}</title>',
        f'<desc>{sx(desc)}</desc>',
        f'<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{sx(title)}</text>',
    ]
    xs = (40, 196, 352, 508)
    widths = (140, 140, 140, 132)
    for index, ((name, line1, line2), x, width) in enumerate(zip(cards, xs, widths)):
        fill, stroke, heading = COLORS[index]
        center = x + width / 2
        lines.extend([
            f'<rect x="{x}" y="44" width="{width}" height="76" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>',
            f'<text x="{center:g}" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="{heading}">{sx(name)}</text>',
            f'<text x="{center:g}" y="86" text-anchor="middle" font-size="11" fill="{stroke}">{sx(line1)}</text>',
            f'<text x="{center:g}" y="104" text-anchor="middle" font-size="11" fill="{stroke}">{sx(line2)}</text>',
        ])
    lines.extend([
        '<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>',
        f'<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">{sx(warning)}</text>',
        '<text x="60" y="190" font-size="11" fill="#7A5A1E">失败关闭：缺少对应观察面时保持P，不用分数、截图或工具存在性补绿</text>',
        '<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>',
        f'<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">{sx(tip)}</text>',
        f'<text x="60" y="270" font-size="11" fill="#534AB7">D07-U{number}：图中平级项不代表升级顺序</text>',
        '</svg>',
    ])
    return "\n".join(lines)


def svg_flow(number: int, title: str, desc: str, cards: list[tuple[str, str, str]], warning: str, tip: str) -> str:
    marker = f"w07d07u{number}a"
    lines = [
        '<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
        f'<title>{sx(title)}</title>',
        f'<desc>{sx(desc)}</desc>',
        f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/></marker></defs>',
        f'<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{sx(title)}</text>',
    ]
    xs = (40, 196, 352, 508)
    for index, ((name, line1, line2), x) in enumerate(zip(cards, xs)):
        width = 132
        fill, stroke, heading = COLORS[index]
        center = x + width / 2
        lines.extend([
            f'<rect x="{x}" y="44" width="{width}" height="76" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>',
            f'<text x="{center:g}" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="{heading}">{sx(name)}</text>',
            f'<text x="{center:g}" y="86" text-anchor="middle" font-size="11" fill="{stroke}">{sx(line1)}</text>',
            f'<text x="{center:g}" y="104" text-anchor="middle" font-size="11" fill="{stroke}">{sx(line2)}</text>',
        ])
        if index < 3:
            lines.append(f'<line x1="{x + 134}" y1="82" x2="{xs[index + 1] - 4}" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>')
    lines.extend([
        '<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>',
        f'<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">{sx(warning)}</text>',
        '<text x="60" y="190" font-size="11" fill="#7A5A1E">任一步失败都停止；不得越过失败节点继续制造下游副作用</text>',
        '<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>',
        f'<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">{sx(tip)}</text>',
        f'<text x="60" y="270" font-size="11" fill="#534AB7">D07-U{number}：箭头只表达这里真实存在的执行顺序</text>',
        '</svg>',
    ])
    return "\n".join(lines)


def svg_layers(number: int, title: str, desc: str, layers: list[tuple[str, str]], warning: str) -> str:
    lines = [
        '<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
        f'<title>{sx(title)}</title>',
        f'<desc>{sx(desc)}</desc>',
        f'<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{sx(title)}</text>',
    ]
    ys = (44, 90, 136, 182)
    for index, ((name, detail), y) in enumerate(zip(layers, ys)):
        fill, stroke, heading = COLORS[index]
        lines.extend([
            f'<rect x="40" y="{y}" width="600" height="36" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>',
            f'<text x="60" y="{y + 23}" font-size="12" font-weight="500" fill="{heading}">{sx(name)}</text>',
            f'<text x="210" y="{y + 23}" font-size="11" fill="{stroke}">{sx(detail)}</text>',
        ])
    lines.extend([
        '<rect x="40" y="240" width="600" height="44" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>',
        f'<text x="60" y="258" font-size="12" font-weight="500" fill="#633806">{sx(warning)}</text>',
        f'<text x="60" y="276" font-size="11" fill="#7A5A1E">D07-U{number}：分层表示职责边界，不表示上层可以绕过下层授权</text>',
        '</svg>',
    ])
    return "\n".join(lines)


def svg_gate(number: int, title: str, desc: str, inputs: list[tuple[str, str]], result: str, foot: str) -> str:
    marker = f"w07d07u{number}g"
    lines = [
        '<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
        f'<title>{sx(title)}</title>',
        f'<desc>{sx(desc)}</desc>',
        f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/></marker></defs>',
        f'<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{sx(title)}</text>',
    ]
    xs = (40, 242, 444)
    for index, ((name, detail), x) in enumerate(zip(inputs, xs)):
        fill, stroke, heading = COLORS[index]
        lines.extend([
            f'<rect x="{x}" y="48" width="156" height="64" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>',
            f'<text x="{x + 78}" y="72" text-anchor="middle" font-size="12" font-weight="500" fill="{heading}">{sx(name)}</text>',
            f'<text x="{x + 78}" y="94" text-anchor="middle" font-size="11" fill="{stroke}">{sx(detail)}</text>',
            f'<line x1="{x + 78}" y1="114" x2="340" y2="150" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>',
        ])
    lines.extend([
        '<rect x="220" y="154" width="240" height="52" rx="12" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>',
        f'<text x="340" y="185" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">{sx(result)}</text>',
        '<rect x="40" y="228" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>',
        f'<text x="60" y="250" font-size="12" font-weight="500" fill="#633806">{sx(foot)}</text>',
        f'<text x="60" y="270" font-size="11" fill="#7A5A1E">D07-U{number}：所有硬项合取；缺一项就保持失败关闭</text>',
        '</svg>',
    ])
    return "\n".join(lines)


UNITS = [
    {
        "n": 1,
        "title": "60～90分钟证据审计与停止条件",
        "quote": "周日像关账，不是临时再开一家工厂",
        "actual": "指导者在共享参考副本上完成44项测试、静态检查和compileall；没有证据证明学习者已启动自己的80分钟计时器。",
        "proves": "参考材料可在当前环境对账，且今天有足够证据做只读复盘。",
        "not": "不证明学习者遵守60～90分钟、不安装软件或能够独立完成复盘，因此时间纪律仍为P。",
        "teach": "先冻结80分钟预算、允许动作和停止条件，再打开任何证据。",
        "progress": "冻结现场 → 只读对账 → 写唯一P0 → 到点停止。",
        "summary": "停止条件也是工程合同；没有它，复盘会退化成无上限返工。",
        "svg": svg_flow(1, "80分钟周复盘：到点停止", "现场冻结、证据对账、唯一P0、保存休息按顺序执行", [("0～10", "冻结Git/日志", "不改代码"), ("10～50", "核对M/S/P", "保存raw"), ("50～70", "写唯一P0", "不并行开工"), ("70～80", "保存并停止", "其余时间休息")], "❌ 周日顺手安装Broker、OPC UA和Modbus会破坏基线", "Java对照：ReviewBudget是不可变值对象，不是后台加班许可"),
        "code": [
            "from dataclasses import dataclass",
            "@dataclass(frozen=True)",
            "class ReviewBudget:",
            "    minutes: int = 80",
            "    def __post_init__(self) -> None:",
            "        if not 60 <= self.minutes <= 90:",
            "            raise ValueError('review must be 60..90 minutes')",
        ],
        "why": [
            ("使用标准值对象表达预算，便于测试而不依赖UI计时器。", "改成全局变量会让边界被任意覆盖。"),
            ("冻结实例，创建后不能把80改成180。", "可变预算会让停止条件失去约束力。"),
            ("给预算一个领域名称，而不是裸整数。", "裸整数无法说明分钟的业务含义。"),
            ("默认80分钟，落在正式计划的60～90范围内。", "默认0会制造立即失败，默认全天会鼓励加班。"),
            ("构造完成前校验，非法对象无法流入复盘流程。", "晚校验会先留下半有效状态。"),
            ("同时冻结上下界，避免只检查最大值漏掉敷衍复盘。", "交换为or会让所有整数都通过。"),
            ("稳定异常使测试能观察违反停止条件。", "静默修正会掩盖原始错误。"),
        ],
        "cases": [
            ("简单", "设置80分钟，只查看Git、测试raw和证据矩阵。", "把复盘当成有入口和出口的工程任务。"),
            ("中等", "发现Mosquitto二进制存在，只登记工具事实，不启动新链路。", "范围控制比追求更多绿色标签更重要。"),
            ("困难", "发现一个安全红灯，记录最小反例和owner，仍不在周日扩展为跨协议修复。", "重大风险需要诚实升级，但不等于无边界返工。"),
        ],
        "principles": ["先冻结预算再审计", "证据查看与代码修改分离", "只保留一个P0", "90分钟无条件停止", "时间纪律无学习者raw前保持P"],
        "java": [("不可变预算", "frozen dataclass", "record ReviewBudget"), ("构造校验", "__post_init__", "compact constructor"), ("停止条件", "ValueError", "IllegalArgumentException"), ("不等价处", "对象不自动计时", "record同样不自动终止线程")],
        "experiments": ("创建60、80、90三个预算并断言成功；保存输出和退出码。", "把条件改成`and`，运行预算测试应让30分钟错误通过并使新增负测变红；恢复后用diff确认。"),
    },
    {
        "n": 2,
        "title": "R-PROTO、R-ROS、M、S、P、N证据分账",
        "quote": "测试灯照到哪一层，结论就只能写到哪一层",
        "actual": "fresh全量44/44为M；静态14个Python文件、static_issues=0与compileall为S；工具可执行文件存在，但没有W07协议raw和ROS Topic raw。",
        "proves": "当前参考合同和静态边界可复核，并能区分旧报告41项与当前44项的快照漂移。",
        "not": "不证明Broker、OPC UA Server、Modbus Simulator、ROS设备状态或生产OT运行。",
        "teach": "把每个结论绑定主体、观察面、raw、命令和限制。",
        "progress": "识别观察面 → 选择等级 → 绑定raw → 写未证明项。",
        "summary": "M和S不是低分，而是对证据照明范围的精确描述。",
        "svg": svg_compare(2, "六类证据：按观察面选，不按期待选", "真实协议、真实ROS、模型测试、静态检查、待验证和未完成必须分开", [("R-PROTO", "真实本地收发", "当前P"), ("R-ROS", "真实Topic输出", "当前P"), ("M / S", "44测试 / 静态0", "本轮已发生"), ("P / N", "待验 / 未完成", "不能隐藏缺口")], "❌ mosquitto或ros2命令存在，不等于W07链路已经运行", "Java对照：enum只封闭词表，附件哈希才连接事实"),
        "code": [
            "from enum import Enum",
            "class Evidence(str, Enum):",
            "    R_PROTO = 'R-PROTO'",
            "    R_ROS = 'R-ROS'",
            "    M = 'M'",
            "    S = 'S'",
            "    P = 'P'",
            "    N = 'N'",
        ],
        "why": [
            ("使用封闭枚举，防止PASS、REAL等自由字符串漂移。", "自由文本会让周统计不可比较。"),
            ("字符串枚举可安全写入Markdown和JSON。", "普通常量无法校验成员资格。"),
            ("协议网络收发单列观察面。", "与M合并会把纯函数冒充Broker。"),
            ("ROS图和Topic原始输出单列。", "字典投影不等于DDS发布。"),
            ("Fake、固定样本和内存端口属于M。", "写成R会扩大结论。"),
            ("AST、compileall和人工审查属于S。", "语法通过不能证明业务行为。"),
            ("计划内但缺少运行证据时使用P。", "用N代替P会逃避核心门槛。"),
            ("确实未完成且无可用证据时使用N。", "省略N会让空白被误读成通过。"),
        ],
        "cases": [
            ("简单", "44项标准库测试通过，登记owner=指导者、level=M。", "证据主体和对象必须同时出现。"),
            ("中等", "`command -v mosquitto`成功，但没有固定Topic收发，R-PROTO仍P。", "工具可用性和目标链路是不同观察面。"),
            ("困难", "旧终审报告写41项，fresh输出为44项；保留两者时间，当前结论采用fresh raw。", "发现证据漂移时要版本化，不能挑更好看的数字。"),
        ],
        "principles": ["证据等级绑定观察面", "工具存在不等于链路运行", "旧报告不能覆盖fresh raw", "每个R标签必须有附件", "核心缺口用P而非N"],
        "java": [("等级词表", "Enum", "enum"), ("证据记录", "frozen dataclass", "record"), ("附件", "path/hash", "URI + digest"), ("不等价处", "Enum不验证事实", "Java enum也不执行命令")],
        "experiments": ("把fresh 44/M、static 0/S、W07 ROS/P分别写入证据表并附命令。", "故意把44项写成R-PROTO，运行证据审查应报观察面不匹配；恢复为M并diff。"),
    },
    {
        "n": 3,
        "title": "11字段Canonical合同与Anti-corruption Layer",
        "quote": "三种协议说不同方言，进业务门前必须换成同一张表",
        "actual": "ContractTests 10项全部通过；静态检查确认冻结字段；MQTT、OPC UA、Modbus都只在Fallback输入上归一化。",
        "proves": "11字段、时间戳、枚举、有限温度和round-trip合同在参考副本中可执行。",
        "not": "不证明真实协议数据完整，也不证明跨语言序列化或Schema迁移已运行。",
        "teach": "把协议细节留在Adapter，把业务判断固定在WorkstationStatus。",
        "progress": "协议快照 → 字段映射 → 合同校验 → Canonical状态。",
        "summary": "Anti-corruption Layer不是复制字段，而是阻断协议方言污染业务层。",
        "svg": svg_flow(3, "三种协议只进入一个Canonical合同", "MQTT、OPC UA、Modbus经各自Adapter汇入11字段WorkstationStatus", [("MQTT", "Topic+JSON", "station匹配"), ("OPC UA", "NodeId+DataValue", "质量映射"), ("Modbus", "寄存器快照", "解码缩放"), ("Canonical", "11字段合同", "统一业务门")], "❌ 缺寄存器时拿旧温度补齐，会伪造完整快照", "Java对照：协议DTO与领域record分离，禁止字段别名渗透"),
        "code": [
            "EXPECTED_FIELDS = ('schema_version', 'station_id', 'event_id', 'sequence',",
            "                   'source_timestamp', 'received_timestamp', 'operating_state',",
            "                   'alarm_code', 'temperature_c', 'quality', 'source_protocol')",
            "actual = tuple(WorkstationStatus.__dataclass_fields__)",
            "if actual != EXPECTED_FIELDS:",
            "    raise ValueError('WorkstationStatus contract drift')",
        ],
        "why": [
            ("第一组冻结版本、身份、事件和顺序。", "改名或换序会破坏序列化与跨协议一致性。"),
            ("第二组冻结双时间戳和设备状态。", "合并成timestamp会失去来源与接收延迟。"),
            ("第三组冻结告警、温度、质量和来源协议。", "删quality会让坏数据看起来可用。"),
            ("从实际dataclass读取字段顺序。", "手写actual会让测试复制生产常量。"),
            ("整组精确比较，禁止缺字段、别名和顺序漂移。", "只检查subset会放过额外歧义字段。"),
            ("稳定失败阻止漂移对象继续进入Gateway。", "静默兼容会让不同Adapter产生不同业务对象。"),
        ],
        "cases": [
            ("简单", "合法MQTT Payload被映射为11字段状态。", "业务层只消费统一合同，不读取Topic细节。"),
            ("中等", "OPC UA BadNoCommunication映射quality=BAD，仍进入统一质量门。", "协议状态码必须转成业务可判定字段。"),
            ("困难", "Modbus缺少寄存器101时拒绝整个快照，不用缓存值补洞。", "合同完整性优先于生成一条看似可用的数据。"),
        ],
        "principles": ["字段名与顺序冻结", "双时间戳不可合并", "有限数值先校验", "协议方言停在Adapter", "缺字段失败关闭"],
        "java": [("Canonical记录", "frozen dataclass", "record"), ("字段反射", "__dataclass_fields__", "RecordComponent"), ("协议Adapter", "Protocol/类", "interface实现"), ("不等价处", "注解不自动校验", "record也需compact constructor")],
        "experiments": ("运行ContractTests并核对10项与11字段顺序。", "把`quality`改名为`status_quality`，字段冻结测试应变红；恢复后重新跑round-trip。"),
    },
    {
        "n": 4,
        "title": "MQTT Topic、QoS 1、Retained与LWT审计",
        "quote": "快递可以重复送，门牌、包裹和生产日期仍要分别核对",
        "actual": "MqttTests 8项全部通过；本机可找到mosquitto与mosquitto_pub，但未启动W07 Broker、未保存固定Topic pub/sub raw。",
        "proves": "Fallback中Topic冻结、JSON/QoS校验、QoS1重复幂等、Retained不提升新鲜度和LWT边界可执行。",
        "not": "不证明真实Broker重连、网络抖动、Session、证书或生产MQTT。R-PROTO保持P。",
        "teach": "把路由、交付保证、新鲜度和连接状态拆成四个问题。",
        "progress": "Topic匹配 → Payload归一化 → Gateway幂等/新鲜度 → LWT单独解释。",
        "summary": "QoS 1允许重复；Retained保存最后消息；LWT只描述客户端连接异常。",
        "svg": svg_compare(4, "MQTT四种语义是平级约束", "Topic、QoS1、Retained、LWT分别回答路由、交付、保留和连接问题", [("Topic", "冻结唯一模板", "station一致"), ("QoS 1", "至少一次", "可能重复"), ("Retained", "Broker保留", "仍查时间"), ("LWT", "连接异常", "不等于设备故障")], "❌ retained=True不能把10分钟前的状态变新鲜", "Java对照：MQTT回调先归一化，再交给单owner幂等门"),
        "code": [
            "match = _MQTT_TOPIC.fullmatch(topic)",
            "if match is None:",
            "    raise ValueError('MQTT topic violates the frozen template')",
            "raw = json.loads(payload)",
            "normalized = dict(raw)",
            "normalized['received_timestamp'] = received_timestamp.isoformat()",
            "status = status_from_mapping(normalized)",
            "if status.station_id != match.group('station_id'):",
            "    raise ValueError('topic station differs from payload')",
        ],
        "why": [
            ("fullmatch要求整个Topic符合唯一模板。", "search会放过多余前后缀。"),
            ("先处理路由失败。", "先解析Payload会浪费资源并扩大攻击面。"),
            ("稳定异常暴露错误Topic。", "静默丢弃会让生产者错误长期隐藏。"),
            ("JSON解析失败立即停止。", "容错猜测可能把脏数据写入业务层。"),
            ("复制输入，避免修改调用者对象。", "原地修改会制造跨回调副作用。"),
            ("接收时间由Gateway侧可信时钟写入。", "信任Payload接收时间会混淆延迟。"),
            ("统一合同负责字段、类型、时间和范围校验。", "每个协议重复校验会产生语义漂移。"),
            ("Topic身份必须与Payload身份一致。", "省略会让station-B数据进入station-A路由。"),
            ("在返回前失败，未产生Gateway副作用。", "晚校验可能已经保存错误状态。"),
        ],
        "cases": [
            ("简单", "固定Topic和合法JSON归一化为MQTT状态。", "路由身份是合同的一部分。"),
            ("中等", "同一event_id因QoS1重复到达，第二次得到DUPLICATE且不重复保存。", "交付重复要由业务幂等吸收。"),
            ("困难", "Retained旧消息通过Broker标志进入，但Gateway按source_timestamp判STALE。", "传输元数据不能覆盖业务新鲜度。"),
        ],
        "principles": ["Topic使用fullmatch", "Topic与Payload身份一致", "QoS1重复由event_id吸收", "Retained仍查新鲜度", "LWT不证明设备故障"],
        "java": [("回调Envelope", "frozen dataclass", "record"), ("Topic正则", "re.fullmatch", "Pattern.matcher.matches"), ("幂等集合", "set", "Set"), ("不等价处", "Fallback无Broker", "Java对象同样无网络证据")],
        "experiments": ("运行8项MqttTests，保存duplicate、retained和LWT三类输出。", "删掉Topic/Payload station比较，`test_topic_payload_station_mismatch_is_rejected`应变红；恢复并diff。"),
    },
    {
        "n": 5,
        "title": "OPC UA Read边界与localhost测试Write",
        "quote": "生产门只开观察窗；测试写入另走有三把锁的小门",
        "actual": "OpcUaTests 10项全部通过；生产Adapter无write/write_value/set_value，远程和越界test-write被拒；本机没有opcua-client，也未运行Server。",
        "proves": "Fallback Read映射、Bad质量、缺Node拒绝、写别名静态门和localhost allowlist策略可执行。",
        "not": "不证明真实DataValue、Subscription、证书、Session或网络Write。R-PROTO保持P。",
        "teach": "生产读取能力与独立模拟器测试写入必须在类型和调用链上分离。",
        "progress": "DataValue质量 → Read归一化 → 生产无Write → 测试Write三重授权。",
        "summary": "localhost、NodeId allowlist和值边界缺一不可，而且测试Client永不进入Agent工具表。",
        "svg": svg_layers(5, "OPC UA职责分层：Read与测试Write不共用入口", "生产读取、Canonical质量门、业务只读、独立测试写入分层", [("生产Adapter", "只接收Read/Subscription快照，不暴露写方法"), ("Canonical质量门", "Bad StatusCode映射BAD，缺Node失败关闭"), ("Gateway与Agent", "只读状态、提出巡检候选，不写设备"), ("独立测试Client", "localhost + Node allowlist + bounds；当前网络运行P")], "❌ 把localhost测试Permit注册成Agent Tool会跨越安全边界"),
        "code": [
            "hostname = urlparse(endpoint).hostname",
            "if hostname not in {'localhost', '127.0.0.1', '::1'}:",
            "    raise PermissionError('localhost-only')",
            "if node_id not in self._allowlist:",
            "    raise PermissionError('node not allowlisted')",
            "minimum, maximum = self._allowlist[node_id]",
            "if isinstance(value, bool) or not minimum <= float(value) <= maximum:",
            "    raise ValueError('value outside allowed bounds')",
            "return LocalWritePermit(endpoint, node_id, float(value))",
        ],
        "why": [
            ("只解析hostname，不用字符串contains判断。", "`localhost.evil`可能骗过模糊比较。"),
            ("精确允许三个loopback名称。", "放宽到内网地址会接近生产控制面。"),
            ("第一把锁失败即停止，尚未生成Permit。", "继续校验会泄露Node allowlist信息。"),
            ("第二把锁限定测试Node。", "任意Node写会触碰生产参数。"),
            ("稳定权限错误便于负测。", "返回False容易被调用者忽略。"),
            ("边界值来自明确allowlist配置。", "硬编码全局范围无法区分Node。"),
            ("拒绝bool并验证数值范围。", "Python中bool是int子类，可能被误当0/1。"),
            ("越界在网络调用前失败。", "晚校验会留下真实写副作用。"),
            ("全部通过后才创建不可变许可。", "先建Permit再校验会产生半授权对象。"),
        ],
        "cases": [
            ("简单", "Good快照归一化为quality=GOOD。", "协议质量必须显式进入Canonical合同。"),
            ("中等", "BadNoCommunication映射BAD，Gateway不保存。", "能读到值不代表值可用。"),
            ("困难", "远程endpoint、未知Node和101.0分别在三道门失败，未调用网络写。", "安全授权需要分层且失败前无副作用。"),
        ],
        "principles": ["生产Adapter不公开Write", "Bad质量不可保存", "测试Write独立类型", "localhost精确匹配", "授权先于副作用"],
        "java": [("URI解析", "urlparse", "URI.getHost"), ("Node allowlist", "dict", "Map<NodeId, Range>"), ("许可对象", "frozen dataclass", "record Permit"), ("不等价处", "Permit不执行网络写", "Java record也不是安全沙箱")],
        "experiments": ("运行10项OpcUaTests，确认生产无写方法和三重授权负测。", "把hostname判断改成`'localhost' in endpoint`，远程伪装地址负测应变红；恢复并重新静态检查。"),
    },
    {
        "n": 6,
        "title": "Modbus地址、寄存器解码与localhost只读",
        "quote": "四个16位格子像量杯；少一个、顺序错一个都不能猜",
        "actual": "ModbusTests 6项全部通过；固定向量解码72.5，远程host、缺寄存器、非uint16和未知枚举均拒绝；本机无modpoll/mbpoll。",
        "proves": "内存寄存器快照的localhost门、完整性、word顺序和枚举映射可执行。",
        "not": "不证明Modbus TCP连接、Unit ID、PDU地址、超时重试或真实PLC；R-PROTO保持P。",
        "teach": "冻结地址表、字顺序、类型、缩放和单位，再允许生成Canonical状态。",
        "progress": "host门 → 寄存器完整性 → uint16 → word解码 → 枚举映射。",
        "summary": "holding register协议上可写，不代表你的Adapter必须或应该暴露写能力。",
        "svg": svg_flow(6, "Modbus只读快照：先验证，再解码", "localhost快照按固定地址、uint16、字序和枚举依次处理", [("localhost", "拒绝远程host", "无网络旁路"), ("100～103", "四寄存器齐全", "缺一即停"), ("uint16+字序", "100 high/101 low", "72.5向量"), ("Canonical", "state/alarm/温度", "只读输出")], "❌ 文档40001与PDU offset 0若混用，可能整体错一位", "Java对照：ByteBuffer必须显式ByteOrder，不能依赖平台默认"),
        "code": [
            "if snapshot.host not in {'localhost', '127.0.0.1', '::1'}:",
            "    raise PermissionError('Modbus fallback is localhost-only')",
            "missing = [a for a in (100, 101, 102, 103) if a not in snapshot.registers]",
            "if missing:",
            "    raise ValueError(f'missing Modbus registers: {missing}')",
            "high, low = snapshot.registers[100], snapshot.registers[101]",
            "temperature = struct.unpack('>f', struct.pack('>HH', high, low))[0]",
            "return temperature",
        ],
        "why": [
            ("先把网络范围冻结为loopback。", "远程地址会把教学代码带入生产OT风险。"),
            ("权限错误发生在读取/解码之前。", "晚拒绝可能已经触发网络副作用。"),
            ("一次计算四个必需地址的缺口。", "逐个用默认值会拼出伪快照。"),
            ("完整性失败单独分支。", "继续解码会抛难定位KeyError。"),
            ("错误包含缺失地址，便于定位映射表。", "只写invalid无法复现。"),
            ("显式冻结高字和低字顺序。", "交换顺序会得到完全不同浮点数。"),
            ("大端16位合并再按IEEE754解释。", "依赖本机默认端序会跨平台漂移。"),
            ("只有所有门通过才返回工程值。", "提前返回会跳过完整性和范围门。"),
        ],
        "cases": [
            ("简单", "固定向量100/101解码为72.5。", "已知向量是字序和浮点解释的最小合同。"),
            ("中等", "寄存器101缺失时列出缺口并停止。", "不完整快照不能用缓存猜测。"),
            ("困难", "远程host即使数据完整也先拒绝，且Adapter无write_register/write_coil。", "数据正确不能抵消权限边界。"),
        ],
        "principles": ["地址基准写入映射表", "缺寄存器失败关闭", "uint16范围显式校验", "字序不依赖平台", "生产写方法为0"],
        "java": [("寄存器映射", "Mapping[int,int]", "Map<Integer,Integer>"), ("二进制解码", "struct", "ByteBuffer"), ("只读接口", "无write方法", "read-only interface"), ("不等价处", "内存快照无TCP", "ByteBuffer也不证明PLC连接")],
        "experiments": ("运行6项ModbusTests并手算固定向量地址/字序。", "交换high/low，`test_local_snapshot_normalizes_known_vector`应变红；恢复后确认72.5。"),
    },
    {
        "n": 7,
        "title": "Equipment Gateway门序、Repository与审计",
        "quote": "先验票、再查时效、再查质量，最后才入库盖章",
        "actual": "Gateway/Repository/Policy 10项全部通过；接受状态保存并审计，重复/乱序/陈旧/BAD不保存，JSONL一行一对象；ROS仅字典投影，psql未连接。",
        "proves": "Fallback门序、幂等副作用、Repository Port、JSONL和Agent只读策略可执行。",
        "not": "不证明并发原子性、进程重启后的幂等恢复、真实ROS发布或PostgreSQL持久化。",
        "teach": "拒绝路径也要审计，但只有全部门通过才保存和提交幂等状态。",
        "progress": "幂等门 → 新鲜度门 → 质量门 → 保存/commit → 巡检候选。",
        "summary": "inspection_candidate是建议，不是自动导航、清警或恢复生产。",
        "svg": svg_flow(7, "Gateway处理顺序决定副作用边界", "幂等、新鲜度、质量、保存审计按顺序执行", [("幂等门", "event_id/sequence", "重复不重触发"), ("新鲜度门", "source time", "STALE不保存"), ("质量门", "GOOD才通过", "BAD不保存"), ("保存+审计", "Repository/JSONL", "候选≠执行")], "❌ 先save再查quality会把BAD状态写入仓库", "Java对照：单事务可同时提交状态、幂等键和审计事件"),
        "code": [
            "decision = self._idempotency.classify(status)",
            "if decision is not GatewayDecision.ACCEPTED:",
            "    return self._reject(status, now, decision, 'IDEMPOTENCY_GATE')",
            "if not status.is_fresh(now, self._max_age_seconds):",
            "    return self._reject(status, now, GatewayDecision.STALE, 'FRESHNESS_GATE')",
            "if status.quality != 'GOOD':",
            "    return self._reject(status, now, GatewayDecision.BAD_QUALITY, 'QUALITY_GATE')",
            "self._repository.save(status)",
            "self._idempotency.commit(status)",
            "return self._accept_and_audit(status, now)",
        ],
        "why": [
            ("先分类重复和乱序，避免后续副作用。", "先save会重复写库和触发候选。"),
            ("只有ACCEPTED继续。", "反向条件会拒绝新事件。"),
            ("拒绝同时审计原因，且不保存状态。", "静默return会丢失事故线索。"),
            ("新鲜度在保存前检查。", "过期状态入库会误导Agent。"),
            ("稳定STALE原因连接门禁与审计。", "把STALE写成ERROR会混淆业务语义。"),
            ("质量是独立门，不能由时间新鲜替代。", "新鲜的BAD数据仍不可用。"),
            ("BAD拒绝不产生Repository副作用。", "先保存后回滚在内存实现中不可靠。"),
            ("全部门通过后才写最新状态。", "提前保存会产生半提交。"),
            ("保存成功后才提交幂等键。", "先commit后save失败会永久吞掉事件。"),
            ("最后生成接受审计和候选。", "候选生成不能越过任何质量门。"),
        ],
        "cases": [
            ("简单", "GOOD且新鲜的新事件保存一次并写ACCEPTED审计。", "成功路径也要能重算副作用。"),
            ("中等", "同event_id第二次到达记DUPLICATE，repository不改变。", "幂等不是返回同结果，而是不重复业务副作用。"),
            ("困难", "若repository.save失败，幂等commit尚未发生；但当前内存链无跨存储事务，生产原子性仍P。", "要区分门序正确与真实事务已经证明。"),
        ],
        "principles": ["拒绝也审计", "所有门在save前", "save后才commit幂等", "候选不等于执行", "JSONL不冒充PostgreSQL"],
        "java": [("Port", "Protocol/抽象类", "interface"), ("门序", "early return", "guard clauses"), ("事务", "内存顺序", "@Transactional"), ("不等价处", "JSONL无数据库事务", "事务注解也需真实DB测试")],
        "experiments": ("运行Gateway与RepositoryPolicy测试，核对10项及JSONL行。", "把`repository.save`移到quality门前，BAD质量测试应发现状态被错误保存；恢复并diff。"),
    },
    {
        "n": 8,
        "title": "Gate A：44项、静态0与安全零路径",
        "quote": "门禁只认本轮原始读数，不认旧报告里更顺眼的数字",
        "actual": "fresh运行44/44、failure/error/skip=0、exit0，M；validate_static显示14个Python文件、static_issues=0、agent_industrial_write_paths=0，S；compileall exit0，S。",
        "proves": "当前参考副本的标准库合同、静态依赖与API暴露边界达到Gate A所需的M/S条件。",
        "not": "旧终审报告41项和跨周12项没有在本轮同一命令重跑；Gate A不证明任何协议网络或ROS运行。",
        "teach": "Gate输入必须包含计数、failure、error、skip、进程退出码和静态退出码。",
        "progress": "测试raw → 静态raw → 安全零路径 → 缺项列表 → Gate A。",
        "summary": "44个绿灯只照亮Fallback合同；Gate A通过不等于Phase 3通过。",
        "svg": svg_gate(8, "Gate A：三组硬证据合取", "动态合同、静态边界、安全零路径同时满足才通过", [("动态M", "44/44，f/e/s=0"), ("静态S", "14文件，issues=0"), ("安全S/M", "工业write路径=0")], "Gate A=M/S通过", "旧报告41项只能作为历史记录；当前结论采用fresh 44项raw"),
        "code": [
            "def gate_a(r):",
            "    tests_ok = r.tests == 44 and r.failed == 0 and r.errors == 0 and r.skipped == 0 and r.test_exit == 0",
            "    static_ok = r.python_files == 14 and r.static_issues == 0 and r.static_exit == 0",
            "    compile_ok = r.compile_exit == 0",
            "    safety_ok = r.agent_industrial_write_paths == 0",
            "    missing = tuple(name for name, ok in {'tests': tests_ok, 'static': static_ok, 'compile': compile_ok, 'safety': safety_ok}.items() if not ok)",
            "    return (not missing, missing)",
        ],
        "why": [
            ("Gate接收结构化raw摘要，而不是一句passed。", "读Markdown结论容易被手工改绿。"),
            ("测试数、三类结果和进程exit全部合取。", "漏error或exit会把崩溃当通过。"),
            ("静态文件数、问题数和脚本exit全部绑定。", "只看issues=0可能忽略脚本失败。"),
            ("compileall单列S，不与业务测试混写。", "语法通过不能提升M。"),
            ("Agent工业写暴露面必须为0。", "把它做成加分项会允许高分抵消安全红灯。"),
            ("收集所有缺项，形成最小补救列表。", "只返回False无法定位红灯。"),
            ("结果和缺口一起返回。", "只返回分数会隐藏致命项。"),
        ],
        "cases": [
            ("简单", "44/44、static0、compile0、writepaths0，Gate A通过M/S。", "通过要附完整输入而不是一句OK。"),
            ("中等", "测试44项全绿但static_exit=1，Gate A失败并返回static。", "动态测试不能替代API静态边界。"),
            ("困难", "旧报告41项、fresh44项并存；按快照时间保存两者，只把fresh输入当前Gate。", "证据漂移需要可追溯，不需要篡改历史。"),
        ],
        "principles": ["failure/error/skip分列", "所有进程exit入Gate", "安全零路径是硬项", "历史与fresh分账", "Gate A不外推运行态"],
        "java": [("Gate输入", "dataclass", "record GateInput"), ("合取", "all/布尔表达式", "Predicate.and"), ("缺口", "tuple", "immutable List"), ("不等价处", "布尔值需raw支撑", "Predicate也不能防手填")],
        "experiments": ("复跑44项、static、compileall并手工填Gate A输入。", "删除`errors==0`条件并构造errors=1，Gate负测应变红；恢复完整合取。"),
    },
    {
        "n": 9,
        "title": "Gate B、Phase 3 partial/P与唯一W08入口",
        "quote": "合同检查过关，只代表车票印好了；列车还没有真正开",
        "actual": "mosquitto、psql、ros2命令可找到；22:04:48 graph只有非W07的fake_robot与rosbag2_recorder，Topic只有parameter_events/rosout；无OPC UA/Modbus客户端。",
        "proves": "本机存在部分后续补验工具，并能确认当前W07协议→Gateway→ROS链未运行。",
        "not": "不证明R-PROTO、R-ROS、PostgreSQL、生产PLC、W05/W06运行门或Phase 3 passed。",
        "teach": "Gate B要求至少一条真实本地协议raw、一条ROS Topic raw和安全边界raw，不能用工具路径替代。",
        "progress": "协议收发 → Canonical Gateway → ROS Topic → 安全零路径 → Phase 3。",
        "summary": "Gate B任一观察面为P，Phase 3只能写partial/P。",
        "svg": svg_gate(9, "Gate B：运行观察面尚未闭环", "协议raw、ROS raw与安全部署证据合取；当前前两项为P", [("R-PROTO", "Broker/Server raw=P"), ("R-ROS", "W07 Topic raw=P"), ("安全部署", "写路径/旁路raw=P")], "Phase 3=partial/P", "psql、mosquitto、ros2存在只是工具事实；PostgreSQL可选且不补协议门"),
        "code": [
            "def gate_b(e):",
            "    protocol_ok = e.protocol in {'MQTT', 'OPC_UA', 'MODBUS'} and bool(e.protocol_raw_hash)",
            "    ros_ok = e.ros_topic == '/equipment_status' and bool(e.ros_raw_hash)",
            "    safety_ok = e.agent_industrial_write_paths == 0 and e.agent_cmd_vel_paths == 0 and bool(e.graph_raw_hash)",
            "    passed = protocol_ok and ros_ok and safety_ok",
            "    return 'passed' if passed else 'partial/P'",
        ],
        "why": [
            ("Gate B只接收运行证据结构。", "与Gate A混用会让M/S填入运行门。"),
            ("协议种类和raw哈希同时要求。", "只填protocol='MQTT'可手工假绿。"),
            ("冻结目标Topic并要求原始输出哈希。", "字典投影无法替代DDS。"),
            ("工业写、cmd_vel和graph制品共同约束安全部署。", "只审Policy源码会漏启动配置旁路。"),
            ("三组硬项严格合取。", "使用or会让一个Broker演示替代ROS和安全链。"),
            ("失败时统一输出partial/P而不是模糊分数。", "写passed会覆盖仍待验证的观察面。"),
        ],
        "cases": [
            ("简单", "本地Mosquitto真实收发完成但无ROS raw，Gate B仍partial/P。", "一个真实观察面不能代替整条链。"),
            ("中等", "ROS Topic存在但来自手工publisher，不经过Gateway，证据不能满足目标链。", "Topic名相同不等于调用链相同。"),
            ("困难", "协议和ROS都绿，但部署中Agent可调用OPC UA Write，安全硬项红，Phase 3仍失败。", "安全权限不能被功能完成度抵消。"),
        ],
        "principles": ["R-PROTO与R-ROS分账", "raw哈希而非手填布尔", "目标调用链必须明确", "安全部署是硬项", "唯一P0不等于补完Gate B"],
        "java": [("运行制品", "path/hash", "Path + MessageDigest"), ("门禁", "纯函数", "domain service"), ("总状态", "字符串/Enum", "enum PhaseStatus"), ("不等价处", "工具路径非运行证据", "classpath依赖也非链路证据")],
        "experiments": ("用当前空W07 graph和无协议raw输入Gate B，确认输出partial/P。", "只设置`protocol='MQTT'`但raw_hash为空；若Gate通过则负测必须变红，恢复双条件。"),
    },
    {
        "n": 10,
        "title": "三语周报、证据归档与真正休息",
        "quote": "专业周报不是把P藏起来，而是把下一步缩到一件事",
        "actual": "英语任务卡和视频oEmbed记录存在，但本地播放、字幕、3～5分钟周报、100～140词日志都未执行；指导者reference fresh对账不代表学习者口述。",
        "proves": "输出模板和自测问题已准备，可用于后续主动表达。",
        "not": "不证明英语听说、独立解释、学习者Git纪律或真正按时休息，均保持P/N。",
        "teach": "用事实、设计、证据、失败路径、限制和唯一下一步组织周报。",
        "progress": "中文事实 → 英文五段 → 保存路径 → 唯一P0 → 停止休息。",
        "summary": "最诚实的周报是Gate A通过、Gate B为P、Phase 3 partial/P。",
        "svg": svg_layers(10, "周报四层：事实、边界、缺口、停止", "D07输出从可核对事实逐层压缩为一个下一动作", [("事实", "44/44=M；static0/compile0=S"), ("边界", "Agent只读；协议/ROS运行未发生"), ("缺口", "R-PROTO=P，R-ROS=P，Phase3=partial/P"), ("停止", "只留W08一个P0；英语输出后休息")], "❌ 视频oEmbed通过不等于本地播放、字幕或主动口述已完成"),
        "code": [
            "def weekly_summary() -> tuple[str, ...]:",
            "    return ('Gate A: 44 tests M and static/compile S passed',",
            "            'Gate B: protocol and W07 ROS runtime P',",
            "            'Phase 3: partial/P',",
            "            'Safety: reference policy M/S; deployment P',",
            "            'Next: one frozen W08 workstation-status rejection test')",
        ],
        "why": [
            ("固定周报顺序，避免只讲成功。", "即兴汇报常漏限制和证据主体。"),
            ("先给可核对Gate A数字和等级。", "只写passed会被误解为运行态。"),
            ("主动暴露协议和ROS缺口。", "删除后Phase 3状态失去原因。"),
            ("给出唯一且不矛盾的总状态。", "写completed会与Gate B冲突。"),
            ("参考Policy与真实部署分账。", "写路径为0不能从单元测试外推整个系统。"),
            ("只保留一个W08第一动作。", "多个P0会让周日重新扩张范围。"),
        ],
        "cases": [
            ("简单", "30秒说出44/M、static/S、Gate B/P、Phase3 partial/P。", "周报从可核对数字开始。"),
            ("中等", "被问mosquitto已存在为何不算R-PROTO，回答缺启动命令和固定Topic raw。", "限制声明必须经得起具体追问。"),
            ("困难", "用3～5分钟同时解释只读边界、旧41与fresh44漂移、唯一W08 P0，然后停止。", "专业沟通要压缩复杂度而不抹掉不确定性。"),
        ],
        "principles": ["先事实后解释", "已证明与未证明同等显眼", "英语输出无raw保持P", "只留一个下一动作", "保存后停止休息"],
        "java": [("口述骨架", "tuple", "immutable List"), ("总状态", "Enum/字符串", "enum"), ("证据附件", "Path", "Path"), ("不等价处", "模板不证明表达", "Java集合也不证明口述完成")],
        "experiments": ("按五段录制3～5分钟周报并保存时长、路径和100～140词日志。", "故意删掉Gate B/P限制，请导师追问并判越级；恢复后用文本diff确认限制回归。"),
    },
]


def render_unit(unit: dict[str, object]) -> str:
    n = unit["n"]
    lines = [
        f'# 知识单元 {n}：{unit["title"]}——“{unit["quote"]}”',
        "",
        f"## {n}.0 运行验证（本机实测输出）",
        "",
        f'**实际发生了什么：** {unit["actual"]}',
        "",
        f'**证明了什么：** {unit["proves"]}',
        "",
        f'**没有证明什么：** {unit["not"]}',
        "",
        f"## {n}.1 开篇点题",
        "",
        f'**本单元教什么：** {unit["teach"]}',
        "",
        f'**递进：** {unit["progress"]}',
        "",
        f'**一句总结：** {unit["summary"]}',
        "",
        str(unit["svg"]),
        "",
        f'> 这张图想钉住：{unit["summary"]}',
        "",
        f"## {n}.2 逐行拆解",
        "",
        "#### 本单元代码锚点",
        "",
        "```python",
        *unit["code"],
        "```",
        "",
        "#### 逐行代码讲解",
        "",
        "| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |",
        "|---|---|---|---|",
    ]
    for index, (code, explanation) in enumerate(zip(unit["code"], unit["why"]), 1):
        why, wrong = explanation
        lines.append(f"| {index} | `{table_code(code)}` | {why} | {wrong} |")
    for level, story, takeaway in unit["cases"]:
        lines.extend(["", f"### {level}案例", "", story, "", f"> **这一段想教会我什么**：{takeaway}"])
    lines.extend(["", f"## {n}.3 知识点总结", ""])
    lines.extend(f"- {item}" for item in unit["principles"])
    lines.extend(["", f"## {n}.4 Java 对照表", "", "| 概念 | Python | Java |", "|---|---|---|"])
    for concept, python, java in unit["java"]:
        lines.append(f"| {concept} | `{table_code(python)}` | `{table_code(java)}` |")
    normal, break_it = unit["experiments"]
    lines.extend([
        "",
        f"## {n}.5 动手实验",
        "",
        f"- **正常/边界实验：** {normal} 保存命令、环境、退出码、raw、owner与限制。",
        f"- **破坏实验：** {break_it} 记录哪个测试变红、失败证明什么、恢复步骤，并再次运行确认绿色。",
        "",
        "---",
        "",
    ])
    return "\n".join(lines)


header = """# W07_D07 导师逐单元指导版（Java 工程背景 · 大白话 + 实测对账）

> **配套文档**：W07_D07_周复盘与休息、三向迁移版详细教程、双轨英语任务卡、W07参考工程与终审报告  
> **指导方式**：证据先行；风险倒推；简单→中等→困难；逐行解释；故障教学；Java迁移  
> **学员画像**：熟悉Java工程，需要迁移到Python、工业协议、ROS 2与IT/OT边界  
> **硬性规则**：周日只审计60～90分钟；不安装、不连接生产OT、不把Fallback冒充真实协议；每单元代码逐行全覆盖  
> **今日主题**：W07与Phase 3证据审计、Gate A/Gate B、唯一W08入口与休息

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
- 未发现opcua-client、modpoll或mbpoll；也没有启动W07 Broker、OPC UA Server、Modbus Simulator或PostgreSQL连接，R-PROTO=P。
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
| PostgreSQL | 7、9 | 可选P | psql存在；无连接与查询raw，不阻塞Gate A |
| 学习者80分钟纪律与英语 | 1、10 | P/N | 无学习者起止、录音、字幕和日志raw |

> 总结：Gate A的参考M/S通过；Gate B缺R-PROTO与R-ROS，Phase 3只能写partial/P。

---
"""


quick = """# 速查卡：W07工业协议与IT/OT周复盘

## 1. 最诚实的证据状态

```text
W07 reference tests=44/44, failure/error/skip=0, M
python_files=14, static_issues=0, compileall exit0, S
R-PROTO=P
R-ROS=P
PostgreSQL=optional P
Gate A=M/S passed
Gate B=P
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
3. 重复、乱序、陈旧和BAD质量都不得保存或触发巡检副作用。
4. Gate A的M/S不能替代Gate B的R-PROTO/R-ROS。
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
7. 当前哪些raw缺失使Gate B保持P？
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
| PostgreSQL | psql存在，无连接raw | 可选P |

## 8. 尚未证明与唯一P0

尚未证明：学习者独立复盘；真实MQTT/OPC UA/Modbus网络；标准状态实际进入ROS 2；PostgreSQL真实事务；进程重启后的幂等；生产OT、设备制动、急停和恢复；W05/W06 Gate B；英语本地播放、字幕、口述与日志。

**唯一P0：** W08-D01先写一个最小失败测试：未知或不可信的WorkstationStatus不得进入Agent巡检决策；不要同时扩展协议安装和Agent权限。

到90分钟保存复盘、停止工作并休息。
"""


document = header + "\n".join(render_unit(unit) for unit in UNITS) + quick
OUT.write_text(document, encoding="utf-8", newline="\n")
print(f"wrote={OUT}")
print(f"bytes={OUT.stat().st_size}")
print(f"lines={document.count(chr(10)) + 1}")
