from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import Iterable


OUT = Path("/mnt/c/Users/Administrator/.codex/visualizations/2026/08/10/019fea36-8d46-7153-a742-904d87b73cd1")


@dataclass(frozen=True)
class Unit:
    title: str
    plain: str
    actual: str
    proves: str
    not_proves: str
    progression: str
    diagram: str
    code: tuple[str, ...]
    why: tuple[str, ...]
    wrong: tuple[str, ...]
    simple: str
    simple_take: str
    medium: str
    medium_take: str
    hard: str
    hard_take: str
    principles: tuple[str, ...]
    java_rows: tuple[tuple[str, str, str], ...]
    normal: str
    break_exp: str


def esc(value: str) -> str:
    return (value.replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


COLORS = {
    "b": ("#E6F1FB", "#185FA5", "#0C447C"),
    "g": ("#EAF3DE", "#3B6D11", "#27500A"),
    "o": ("#FAEEDA", "#BA7517", "#633806"),
    "p": ("#EEEDFE", "#534AB7", "#3C3489"),
}


def _svg_start(uid: str, title: str, desc: str, heading: str, marker: bool = False) -> list[str]:
    lines = [
        '<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
        f'<title>{esc(title)}</title>',
        f'<desc>{esc(desc)}</desc>',
    ]
    if marker:
        lines.append(f'<defs><marker id="{uid}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/></marker></defs>')
    lines.append(f'<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{esc(heading)}</text>')
    return lines


def _card(x: int, y: int, w: int, h: int, color: str, title: str, a: str, b: str = "") -> list[str]:
    bg, stroke, head = COLORS[color]
    cx = x + w // 2
    result = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>',
        f'<text x="{cx}" y="{y+24}" text-anchor="middle" font-size="12" font-weight="500" fill="{head}">{esc(title)}</text>',
        f'<text x="{cx}" y="{y+46}" text-anchor="middle" font-size="11" fill="{stroke}">{esc(a)}</text>',
    ]
    if b:
        result.append(f'<text x="{cx}" y="{y+64}" text-anchor="middle" font-size="11" fill="{stroke}">{esc(b)}</text>')
    return result


def _bar(y: int, color: str, main: str, detail: str) -> list[str]:
    bg, stroke, head = COLORS[color]
    return [
        f'<rect x="40" y="{y}" width="600" height="56" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>',
        f'<text x="60" y="{y+23}" font-size="12" font-weight="500" fill="{head}">{esc(main)}</text>',
        f'<text x="60" y="{y+43}" font-size="11" fill="{stroke}">{esc(detail)}</text>',
    ]


def compare(uid: str, title: str, heading: str, cards: tuple[tuple[str, str, str, str], ...], warn: str, evidence: str) -> str:
    lines = _svg_start(uid, title, heading + "；" + warn, heading)
    widths = [132, 132, 132, 132]
    xs = [40, 196, 352, 508]
    for x, w, item in zip(xs, widths, cards):
        lines += _card(x, 48, w, 76, *item)
    lines += _bar(150, "o", warn, "风险不能由看起来合理的值、工具存在或总分抵消")
    lines += _bar(228, "p", evidence, "Java 对照：强类型值对象 + 显式验证；类型本身不产生运行证据")
    lines.append('</svg>')
    return "\n".join(lines)


def flow(uid: str, title: str, heading: str, cards: tuple[tuple[str, str, str, str], ...], warn: str, evidence: str) -> str:
    lines = _svg_start(uid, title, heading + "；" + warn, heading, True)
    xs = [40, 196, 352, 508]
    for idx, (x, item) in enumerate(zip(xs, cards)):
        lines += _card(x, 48, 132, 76, *item)
        if idx < 3:
            lines.append(f'<line x1="{x+134}" y1="86" x2="{x+152}" y2="86" stroke="#888780" stroke-width="1.5" marker-end="url(#{uid})"/>')
    lines += _bar(150, "o", warn, "任一门失败都停止；不更新可信状态，也不产生后续动作")
    lines += _bar(228, "p", evidence, "每个箭头都表示真实依赖或顺序；没有关系就不画箭头")
    lines.append('</svg>')
    return "\n".join(lines)


def layers(uid: str, title: str, heading: str, rows: tuple[tuple[str, str, str], ...], warn: str, evidence: str) -> str:
    lines = _svg_start(uid, title, heading + "；" + warn, heading)
    ys = [48, 94, 140, 186]
    cols = ["b", "g", "o", "p"]
    for y, color, row in zip(ys, cols, rows):
        bg, stroke, head = COLORS[color]
        lines += [
            f'<rect x="40" y="{y}" width="600" height="38" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>',
            f'<text x="60" y="{y+24}" font-size="12" font-weight="500" fill="{head}">{esc(row[0])}</text>',
            f'<text x="230" y="{y+24}" font-size="11" fill="{stroke}">{esc(row[1])}</text>',
            f'<text x="475" y="{y+24}" font-size="11" fill="{stroke}">{esc(row[2])}</text>',
        ]
    lines += _bar(232, "o", warn, evidence)
    lines.append('</svg>')
    return "\n".join(lines)


def gate(uid: str, title: str, heading: str, cards: tuple[tuple[str, str, str, str], ...], warn: str, evidence: str) -> str:
    lines = _svg_start(uid, title, heading + "；" + warn, heading)
    positions = [(40, 48), (352, 48), (40, 134), (352, 134)]
    for (x, y), item in zip(positions, cards):
        lines += _card(x, y, 288, 70, *item)
    lines += _bar(222, "o", warn, evidence)
    lines.append('</svg>')
    return "\n".join(lines)


def line_table(unit: Unit) -> str:
    rows = ["| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |", "|---|---|---|---|"]
    for i, (code, why, wrong) in enumerate(zip(unit.code, unit.why, unit.wrong), 1):
        safe = code.replace("|", "\\|")
        rows.append(f"| {i} | `{safe}` | {why} | {wrong} |")
    return "\n".join(rows)


def unit_md(i: int, unit: Unit) -> str:
    code = "\n".join(unit.code)
    principles = "\n".join(f"- {x}" for x in unit.principles)
    jrows = "\n".join(f"| {a} | {b} | {c} |" for a, b, c in unit.java_rows)
    return f'''# 知识单元 {i}：{unit.title}——“{unit.plain}”

## {i}.0 运行验证（本机实测输出）

**实际发生了什么：** {unit.actual}

**证明了什么：** {unit.proves}

**没有证明什么：** {unit.not_proves}

## {i}.1 开篇点题

**本单元教什么：** {unit.title}背后的工程判断，不只记术语。

**递进：** {unit.progression}

**一句总结：** {unit.plain}

{unit.diagram}

> 这张图想钉住：{unit.plain}

## {i}.2 逐行拆解

#### 本单元代码锚点

```python
{code}
```

#### 逐行代码讲解

{line_table(unit)}

### 简单案例

{unit.simple}

> **这一段想教会我什么**：{unit.simple_take}

### 中等案例

{unit.medium}

> **这一段想教会我什么**：{unit.medium_take}

### 困难案例

{unit.hard}

> **这一段想教会我什么**：{unit.hard_take}

## {i}.3 知识点总结

{principles}

## {i}.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
{jrows}

## {i}.5 动手实验

- **正常/边界实验：** {unit.normal}
- **破坏实验：** {unit.break_exp}

---
'''


def u(**kwargs: object) -> Unit:
    return Unit(**kwargs)  # type: ignore[arg-type]


D05 = [
u(title="四类数据区与只读能力", plain="协议可能可写，不等于项目授权写", actual="fresh 44项中，`LocalModbusReadAdapter` 无 `write_register/write_coil` 的负向测试通过；对象类型本身只在教程和受控设计中审查。", proves="公开 Modbus Fallback Adapter 没有两种常见写方法（M），Agent 工业写动作被策略拒绝（M）。", not_proves="未打开 Modbus TCP 连接，也未验证真实设备的 Coil/Register 权限模型；协议对象语义当前为 S/P。", progression="bit/word → 对象类型 → 功能权限 → 窄端口 → Agent能力为零", diagram=compare("d05u1","D05单元1 四类Modbus对象","先辨对象，再谈访问权限",(("b","Coil","1 bit","协议可能读写"),("g","Discrete Input","1 bit","通常只读"),("o","Input Register","16 bit","通常只读"),("p","Holding Register","16 bit","项目只读")),"禁止从Holding推导写权限","实测：Adapter写方法缺席=M；真实协议=P"),
code=("from enum import Enum","class ObjectKind(str, Enum):","    COIL = 'coil'","    DISCRETE_INPUT = 'discrete_input'","    INPUT_REGISTER = 'input_register'","    HOLDING_REGISTER = 'holding_register'","ALLOWED_READ_OBJECT = ObjectKind.HOLDING_REGISTER"),
why=("使用封闭枚举避免自由文本。","把对象类型定义为领域词表。","Coil是单bit对象。","离散输入与Coil语义分开。","输入寄存器与保持寄存器分开。","明确当前读目标。","由受控配置选择唯一对象。"),
wrong=("字符串拼写漂移不会被集中发现。","调用者可传任意对象名。","省略后会把bit对象混入word解码。","混同会错误选择功能码。","混同会错误使用保持寄存器表。","误删会丢失今日核心对象。","若由Agent传入，能力边界被扩大。"),
simple="把温度标为两个 Holding Registers；两个 word 属于同一个 32 位测量值，不是两次独立采样。", simple_take="先确定数据模型，再决定如何读取。", medium="业务只调用 `read_snapshot(station_id)`，Adapter 在受控寄存器表里决定对象和地址。", medium_take="窄端口能让未授权能力根本不可表达。", hard="审查 `execute(host, function, address, values)` 这类万能接口：即使默认 `write=False`，它仍把危险能力带入调用面，应拆除而非靠提示词约束。", hard_take="能力最小化比运行时布尔开关更可靠。", principles=("对象类型、数据宽度与访问权限分别建模。","Holding Register可写是协议能力，不是项目授权。","业务层只传可信station_id。","没有授权的写方法不进入公开API。"), java_rows=(("有限类型","`Enum`","`enum`"),("只读端口","`Protocol`仅read","interface仅read"),("不可变计划","frozen dataclass","record"),("不等价处","类型注解不自动鉴权","interface也不证明真实设备权限")), normal="运行 `test_adapter_exposes_no_write_method`，保存44项总输出和该测试名；确认 `dir(Adapter)` 不含写方法。", break_exp="临时给 Adapter 增加 `write_register`，预期该测试变红；撤销改动，运行 `git diff --exit-code` 或人工diff确认恢复，再重跑。"),
u(title="ADU、PDU、功能码与响应边界", plain="TCP送来的是字节流，只有完整且匹配的协议帧才是数据。", actual="参考实现没有 Socket、MBAP、transaction id 或功能码解析器；44项测试不观察真实 Modbus 帧。", proves="仅证明内存快照可归一化（M）；ADU/PDU和异常功能码知识来自教程/规范审查（S），运行仍P。", not_proves="不证明拆包、粘包、事务匹配、Unit ID、byte count或0x83异常响应已实现。", progression="TCP字节流 → MBAP事务 → PDU功能码 → 响应匹配 → 异常停止", diagram=flow("d05u2","D05单元2 Modbus帧边界","响应必须逐层匹配后才可解码",(("b","TCP bytes","可能拆包/粘包","不是消息边界"),("g","MBAP","transaction/length","匹配请求"),("o","PDU","function=03","0x83是异常"),("p","领域值","完整后解码","否则拒绝")),"禁止把0x83后的异常码解成温度","当前只做合同审查S；网络帧P"),
code=("def response_kind(function: int) -> str:","    if not 0 <= function <= 0xFF:","        raise ValueError('function_out_of_range')","    if function & 0x80:","        return 'PROTOCOL_EXCEPTION'","    return 'NORMAL' if function == 0x03 else 'MISMATCH'"),
why=("把判定集中为纯函数。","先限制单字节范围。","越界输入稳定失败。","最高位区分异常响应。","保留协议异常语义。","只接收冻结的功能码03。"),
wrong=("散落判断会出现不一致。","Python大整数会被错误接受。","截断会掩盖坏帧。","先解码会把异常载荷当数据。","归为普通失败会丢异常码语义。","默认接受其他功能码会扩大能力。"),
simple="请求03，响应03：只有在事务、长度、Unit ID也匹配后，才进入寄存器解码。", simple_take="功能码匹配只是帧门的一项。", medium="请求03，响应83：记录 `PROTOCOL_EXCEPTION`，停止解码，不能把后续异常码当 byte count。", medium_take="错误响应需要独立语义，不能尽量解析。", hard="一次 `recv` 只拿到5字节或同时拿到两帧都可能正常；生产解析器要按MBAP length累积和消费，本日未实现所以保持P。", hard_take="传输边界和应用帧边界不是一回事。", principles=("先验证长度与请求身份，再解释PDU。","异常功能码不能走正常解码。","连接成功不等于协议数据有效。","未实现网络解析必须标P。"), java_rows=(("无符号字节","`int`范围门","`byte & 0xff`"),("缓冲区","`bytes/bytearray`","`ByteBuffer`"),("错误分类","Enum/字符串码","sealed hierarchy/enum"),("不等价处","纯函数未收包","ByteBuffer也不保证完整帧")), normal="对03、83、06运行表驱动断言，预期 NORMAL、PROTOCOL_EXCEPTION、MISMATCH。明确这是新增纯函数M，不是R-PROTO。", break_exp="把 `function & 0x80` 删除，预期83用例变红；恢复后重跑并diff。"),
u(title="文档地址与PDU offset的证据链", plain="40101与100必须有出处，不能靠“加一减一试到能读”。", actual="Modbus Fallback 测试对固定键100～103做完整性检查，并验证缺101失败；参考实现没有文档地址40101、功能码或map revision字段。", proves="固定offset集合与缺寄存器拒绝为M；40101→100的地址证明、修订绑定和真实Illegal Address为S/P。", not_proves="不证明任何厂商设备都遵循40001+offset，也不证明真实功能码03请求发出。", progression="设备手册 → 对象类型 → 文档地址 → PDU offset → 修订/哈希", diagram=flow("d05u3","D05单元3 地址证明","地址转换必须能追溯到受控手册",(("b","设备手册","对象=Holding","revision固定"),("g","文档地址","40101","人类展示"),("o","PDU offset","100","zero-based"),("p","合同测试","缺101拒绝=M","真实请求=P")),"禁止遇错后自动尝试±1","同一个合理值也可能来自错误字段"),
code=("from dataclasses import dataclass","@dataclass(frozen=True)","class AddressProof:","    document_address: int","    pdu_offset: int","    revision: str","    def valid(self) -> bool:","        return (self.document_address, self.pdu_offset, self.revision) == (40101, 100, 'sim-map-v1')"),
why=("使用值对象表达证据。","冻结后防止运行时漂移。","把三项绑定成一个证明。","保留手册展示地址。","保留实际协议偏移。","绑定资料修订。","纯判定便于测试。","三项必须整体一致。"),
wrong=("散落整数无法追溯。","可变会让测试和运行配置不同。","只存offset看不出来源。","删除后无法审计换算。","删除后调用者可能直接用40101。","手册升级后测试仍假绿。","隐藏I/O会使失败有副作用。","只比较其中一项会接受漂移。"),
simple="教程模拟表明确写 `40101 / offset 100 / sim-map-v1`，三者同时通过才接受。", simple_take="地址不是魔法数字，而是带来源的配置事实。", medium="缺少寄存器101时，Fallback 明确报 `missing Modbus registers`，不补0、不换邻居地址。", medium_take="明确失败比碰巧读到邻居字段更安全。", hard="真实设备返回 Illegal Data Address 时，保存请求与异常码、停止自动重试，由人核对型号/修订；不得扫描或试探邻居。", hard_take="配置错误不应通过网络试错解决。", principles=("对象类型与地址换算同时记录。","设备手册是事实源，Agent不是。","地址异常不做±1猜测。","配置修订进入证据。"), java_rows=(("地址证明","frozen dataclass","record"),("配置校验","tuple equality","compact constructor"),("配置哈希","hashlib","MessageDigest"),("不等价处","本教程换算非通用规则","record不能证明厂商地址")), normal="运行缺101测试并构造三项正确的 AddressProof；保存M/S分账。", break_exp="把offset改101，预期 `valid()` 为False；恢复100并diff，禁止通过修改expected来“修绿”。"),
u(title="字节序、字序、有符号与缩放", plain="四个转换旋钮必须分别冻结，数值看起来正常也可能完全错。", actual="`test_local_snapshot_normalizes_known_vector` 用 `>HH`/`>f` 将0x4291、0x0000解为72.5并通过（M）。参考测试没有覆盖交换word、signedness或scale。", proves="固定big-byte/big-word float32正常向量为M；uint16越界拒绝为M。", not_proves="不证明所有字序组合、缩放、有符号量或真实设备编码；这些保持S/P。", progression="uint16范围 → byte order → word order → 位型 → finite/领域范围", diagram=layers("d05u4","D05单元4 四个解码决定","解码不是一个endianness开关",(("输入","word0=0x4291, word1=0x0000","先验uint16"),("排列","byte=big；word=big","不能互相替代"),("解释","IEEE-754 float32","72.5"),("领域门","finite且[-40,180]","否则拒绝")),"交换word仍可能得到有限小数","实测仅固定向量M；其他组合P"),
code=("import math, struct","def decode_temperature(high: int, low: int) -> float:","    if not all(0 <= word <= 0xFFFF for word in (high, low)):","        raise ValueError('register_not_uint16')","    value = struct.unpack('>f', struct.pack('>HH', high, low))[0]","    if not math.isfinite(value) or not -40.0 <= value <= 180.0:","        raise ValueError('temperature_out_of_range')","    return value"),
why=("标准库完成显式位型转换。","输入两个有顺序的word。","窄化前检查范围。","稳定拒绝坏寄存器。","显式big字节/字序。","先finite再做领域范围。","统一失败码。","只返回通过所有门的值。"),
wrong=("手写别名转换易错。","交换参数会改变word order。","先截断会丢越界证据。","继续执行可能产生错误温度。","省略前缀依赖主机默认。","NaN可绕过朴素比较。","默认值会伪造GOOD。","提前返回会跳过领域门。"),
simple="已知 `0x4291 0x0000` 精确得到72.5，而不是只断言“在合理范围”。", simple_take="固定十六进制向量是编码契约。", medium="把word交换后可能得到有限极小值；`isfinite`仍通过，必须由expected=72.5断言杀死。", medium_take="合理性检查不能替代已知答案。", hard="若设备字段实际为有符号整数×0.1，必须另建decoder；不能复用float32路径后再乘0.1。", hard_take="signedness、scale和浮点位型是独立决策。", principles=("窄化前验证uint16。","byte order与word order分别配置。","先检查finite，再检查领域范围。","expected来自独立事实，不由被测函数生成。"), java_rows=(("二进制解码","`struct`","`ByteBuffer.order`"),("finite","`math.isfinite`","`Float.isFinite`"),("无符号word","int+范围门","short转无符号int"),("不等价处","Python int无固定宽度","Java short有符号仍需处理")), normal="重跑已知72.5与70000越界测试，记录两种M观察面。", break_exp="将格式从 `>HH` 改为 `<HH` 或交换参数，预期固定向量测试变红；恢复并diff。"),
u(title="固定测试向量与变异红灯", plain="expected必须来自独立事实，否则两份同错代码也会一起绿。", actual="fresh Modbus测试覆盖72.5正常值、缺寄存器、70000越界和未知状态99；共6个Modbus测试全部通过。未运行mutation工具。", proves="当前这些确定输入/拒绝路径为M。", not_proves="不证明NaN/Inf、温度上下界、交换word、alarm未知值或所有寄存器组合；mutation能力为P。", progression="已知raw → 独立expected → 正常/边界/失败 → 变异 → 红灯归因", diagram=gate("d05u5","D05单元5 测试向量","测试向量要能杀死最可能的错误",(("g","正常","4291/0000","72.5=M"),("b","完整性","缺101","明确拒绝=M"),("o","范围","70000","uint16拒绝=M"),("p","枚举","state=99","拒绝=M")),"尚缺：word交换、NaN/Inf、alarm=99","mutation未实跑，不能写已杀死"),
code=("VECTORS = (","    ((0x4291, 0x0000), 72.5),","    ((0xC220, 0x0000), -40.0),","    ((0x4334, 0x0000), 180.0),",")","for words, expected in VECTORS:","    assert abs(decode_temperature(*words) - expected) <= 1e-6"),
why=("把向量集中成数据表。","正常值来自独立编码事实。","下界是允许值。","上界是允许值。","关闭不可变向量。","每项用同一契约运行。","用明确且小的容差比较。"),
wrong=("散落expected难审查。","由decoder反算会同错。","漏下界会放错比较符。","漏上界同样会漏边界。","列表被运行时修改会失真。","只跑第一项会丢覆盖。","容差过大会让错字序通过。"),
simple="用参考现有72.5向量验证正常路径，标M。", simple_take="正常向量证明一条明确编码路径。", medium="补上下界和未知alarm测试；它们在实际运行前只能算新增测试计划P。", medium_take="边界与枚举总映射能阻止失败开放。", hard="故意交换word、把 `>` 改 `>=`、把未知状态默认RUNNING；每个变异应由不同测试变红。当前未执行，诚实写P。", hard_take="测试质量要用它能否暴露错误判断。", principles=("expected不调用生产decoder生成。","边界值和边界外分别测试。","未知枚举必须失败关闭。","未运行mutation不得声称通过。"), java_rows=(("参数化","tuple/subTest","JUnit parameterized"),("浮点断言","abs<=eps","assertEquals(delta)"),("异常断言","assertRaises","assertThrows"),("不等价处","当前表不是已运行测试","测试源存在也不等于执行")), normal="运行现有6个Modbus测试，单独保存测试名与总结果；新增向量若写入后再独立记录。", break_exp="交换word，预期72.5测试红；恢复并确认测试绿色。若未实际执行，只在实验计划中写“预期”。"),
u(title="一致快照与撕裂读取", plain="一次拿到四个word，不自动等于设备在同一时刻冻结了四个事实。", actual="参考实现要求100～103四个键齐全，缺101明确失败；WorkstationStatus测试验证received不早于source。没有版本双读或真实块读取。", proves="内存快照完整性与时间顺序为M。", not_proves="不证明设备原子快照、TCP连续块读取、版本双读、跨请求一致性或断线缓存策略。", progression="完整集合 → 宽类型校验 → 时间顺序 → 版本一致 → 领域投影", diagram=flow("d05u6","D05单元6 一致快照","完整性与原子性是两张不同证件",(("b","read block","100..103","计划/P"),("g","完整性","四个键齐","缺失拒绝=M"),("o","一致性","version前=后","当前未实现"),("p","投影","11字段","仅合格快照")),"禁止把四次单读拼成“同一时刻”","块读取缩小窗口但不替设备保证原子"),
code=("REQUIRED = frozenset({100, 101, 102, 103})","def complete(registers: dict[int, int]) -> bool:","    return REQUIRED <= registers.keys()","def time_order(source, received) -> bool:","    return received >= source","def accept_snapshot(registers, source, received) -> bool:","    return complete(registers) and time_order(source, received)"),
why=("冻结必需寄存器集合。","完整性检查独立可测。","允许额外键但不缺必需键。","把时间顺序单独命名。","接收不能早于来源。","组合门没有I/O副作用。","两道门必须同时通过。"),
wrong=("列表被修改会漂移。","散落检查容易漏键。","用等号会不必要拒绝扩展字段。","省略会掩盖时间倒退。","反向比较会接受坏时间。","校验中写库会留下半状态。","用or会失败开放。"),
simple="四个键齐、received晚于source，进入解码。", simple_take="完整性和时间顺序是最小快照门。", medium="缺101时整帧拒绝，不用0补齐，也不只保留状态/告警。", medium_take="部分数据不能伪装成完整领域事实。", hard="设备在温度读取后切换ALARM；若没有块原子或版本寄存器，只能标UNCERTAIN/拒绝，不能由教程替设备手册承诺一致。", hard_take="一致性结论必须来自设备模型和运行证据。", principles=("完整不等于原子。","块读取不能替代设备一致性说明。","source/received时间都保留。","缺数据时不产生GOOD状态。"), java_rows=(("快照","frozen dataclass","record"),("必需键","frozenset","Set.of"),("时间","aware datetime","Instant"),("不等价处","内存dict无设备原子性","不可变record也无设备锁")), normal="运行缺101和received-before-source测试，确认都拒绝；分别标M。", break_exp="把 `and` 改成 `or`，预期缺寄存器或倒退时间样例被错误接受，针对性测试应红；恢复并diff。"),
u(title="错误分类、超时与有限重试", plain="超时可以重试，非法地址不能靠换地址重试。", actual="参考44项覆盖远程host、缺寄存器、未知状态、坏质量、stale等拒绝；没有Modbus timeout、协议异常、连接拒绝、response mismatch或重试预算实现。", proves="现有失败路径分类与不保存行为的部分观察面为M。", not_proves="不证明真实连接错误、总deadline、退避、异常码映射或重试后无残留；这些为P。", progression="库错误 → 稳定领域码 → retryable判断 → 总deadline → 无副作用", diagram=compare("d05u7","D05单元7 错误语义","错误类别决定是否重试，而不是catch次数",(("b","TIMEOUT","有限重试","当前P"),("g","UNAVAILABLE","有限重试","当前P"),("o","PROTOCOL","不盲重试","当前P"),("p","POLICY/DECODE","立即拒绝","部分M")),"禁止重试时修改host、offset或功能码","缓存存在不等于本次来源可用"),
code=("from enum import Enum","class ReadError(str, Enum):","    TIMEOUT = 'SOURCE_TIMEOUT'","    PROTOCOL = 'PROTOCOL_EXCEPTION'","    POLICY = 'POLICY_DENIED'","def retry_budget(error: ReadError) -> int:","    return 2 if error is ReadError.TIMEOUT else 0"),
why=("稳定枚举需要标准库。","封闭领域错误集合。","超时与协议异常分开。","异常响应保留协议语义。","权限拒绝不伪装网络错误。","预算决策是纯函数。","只给超时有限预算。"),
wrong=("自由字符串会随库版本漂移。","catch-all会吞语义。","与配置错混同会无效重试。","与timeout混同会隐藏设备异常。","重试policy会越权。","函数带sleep难测试。","所有错误重试会放大故障。"),
simple="Fallback normalize在字段处理前拒绝remote host；该对象没有网络I/O，真实Client是否在发请求前拒绝仍为P。", simple_take="最早安全门是设计目标，只有经过真实调用面才能获得运行证据。", medium="timeout最多2次且受总deadline限制；当前只写设计，不写已验证。", medium_take="可重试不等于无限重试。", hard="Repository里有上次GOOD状态但本次读取超时：返回来源不可用/旧状态age，不刷新source time，不生成候选。", hard_take="缓存命中与来源成功必须分账。", principles=("错误码与第三方文本解耦。","配置/策略错误不重试。","重试不改变请求语义。","超时后不伪造新时间。"), java_rows=(("错误枚举","Enum","enum/sealed"),("超时","TimeoutError","TimeoutException"),("重试预算","pure function","RetryPolicy"),("不等价处","计划未打开Socket","Java异常也不证明网络运行")), normal="运行remote/missing/unknown/stale负测，按实际错误与副作用记M。", break_exp="把POLICY也设为2次重试，预期策略测试变红；恢复。真实timeout注入未实现时保持P。"),
u(title="localhost、read-only与Zone/Conduit", plain="主机白名单、接口只读和网络分区是三道不同防线。", actual="remote host `192.0.2.10` 被Fallback拒绝（M）；Adapter无write方法测试通过（M）；静态检查14文件、写路径0、issues0（S）。", proves="受测类的精确loopback策略、公开写面和AST检查范围成立。", not_proves="不证明DNS重绑定防护、端口502隔离、真实防火墙、IEC 62443符合性或生产OT安全。", progression="Tool无host → Adapter精确loopback → 无write API → Zone/Conduit → 物理安全外置", diagram=layers("d05u8","D05单元8 三道防线","只读安全要从能力、主机和网络同时收紧",(("Agent/API","只给station_id","无host/function"),("Adapter","loopback精确集合","无write方法"),("Test Zone","Dictionary/未来Simulator","只读Conduit"),("OT安全","分区/联锁/人工授权","教程无控制权")),"❌ 扫描网络、连接未知PLC、复位联锁","M/S只覆盖参考代码；部署与硬件P/N"),
code=("LOOPBACK = frozenset({'localhost', '127.0.0.1', '::1'})","def authorize(host: str, operation: str) -> None:","    if host not in LOOPBACK:","        raise PermissionError('remote_host_denied')","    if operation != 'read_holding_registers':","        raise PermissionError('non_read_denied')"),
why=("精确集合优于前缀。","在Fallback normalize入口先做策略检查。","非本地默认拒绝。","稳定错误供审计。","只允许唯一读操作。","写/未知操作失败关闭。"),
wrong=("startsWith 127可能过宽。","连接后授权已产生副作用。","默认允许会触达未知OT。","只记日志仍可能继续。","通用execute扩大能力。","写操作可能进入Adapter。"),
simple="localhost + read_holding_registers通过；这是策略允许，不是网络读取成功。", simple_take="授权通过与执行成功是两种证据。", medium="192.0.2.10在Fallback normalize入口立即抛PermissionError；该对象根本没有网络I/O，所以不能外推为真实Client已证明请求前拒绝。", medium_take="测试结论只能覆盖它真实经过的调用面。", hard="即使将来启用Modbus安全扩展，也不能取消Zone、资产清单、最小权限、审计和物理联锁。", hard_take="协议安全功能不是连接生产PLC的许可证。", principles=("loopback使用精确allowlist。","只读要由API形状和策略共同证明。","网络分区不由单元测试替代。","物理E-stop不属于Agent能力。"), java_rows=(("allowlist","frozenset","Set.of"),("拒绝","PermissionError","SecurityException"),("只读接口","Protocol","interface"),("不等价处","M/S不证明防火墙","Java安全框架也非IEC认证")), normal="重跑remote host、无write方法、validate_static三项；分别保存M/M/S。", break_exp="给LocalModbusReadAdapter加 `write_coil`，预期单测和静态门至少一个变红；撤销、diff、重跑。"),
u(title="寄存器快照到WorkstationStatus", plain="协议细节止于Adapter，业务只看11字段领域事实。", actual="已知Modbus快照归一化为72.5和source_protocol=MODBUS（M）；合同round-trip、冻结11字段与Gateway候选逻辑也通过（M）。", proves="各组件的字段合同、固定向量和候选门可执行。", not_proves="没有专门测试“Modbus Adapter→Gateway→ROS Topic”完整链，也没有实际ROS publisher；组合运行和R-ROS为P。", progression="寄存器 → 解码/枚举 → 11字段 → freshness/quality → 候选而非动作", diagram=flow("d05u9","D05单元9 领域归一化","协议字段必须在Adapter边界内消失",(("b","寄存器","100..103","协议细节"),("g","Modbus Adapter","72.5/RUNNING","source=MODBUS"),("o","11字段状态","时间/质量/序列","统一合同"),("p","Gateway","candidate only","无导航")),"禁止业务读取register[100]或刷新source time","组件M不自动成为ROS运行证据"),
code=("def inspection_candidate(status, now) -> bool:","    age = (now - status.source_timestamp).total_seconds()","    if age < 0 or age > 5:","        return False","    if status.quality != 'GOOD':","        return False","    return status.operating_state == 'ALARM' or status.alarm_code != 'NONE'"),
why=("候选决策只依赖领域对象。","使用source time计算年龄。","未来和过期都拒绝。","失败时不产生候选。","质量门独立。","BAD/UNCERTAIN不行动。","只有新鲜GOOD告警成为候选。"),
wrong=("读取寄存器会让业务耦合协议。","用received time可伪造新鲜。","忘负数会接受未来时间。","继续执行可能生成动作。","忽略质量会用坏数据。","默认GOOD失败开放。","直接导航会越过批准与W06。"),
simple="Modbus快照转11字段，断言temperature和source_protocol。", simple_take="Adapter的价值是消灭协议泄漏。", medium="GOOD且2秒旧的ALARM只产生inspection_candidate；还不是NavigationRequest。", medium_take="数据条件满足不等于获得动作授权。", hard="超时后保留上一状态原source time，查询者看到stale；不能新建GOOD状态刷新时间。", hard_take="失败状态不能被“最新接收时间”粉饰。", principles=("统一合同恰好11字段。","协议来源用于审计，不改变安全门。","候选不是导航命令。","ROS投影纯函数仅为M/S。"), java_rows=(("领域值","frozen dataclass","record"),("投影","pure function","mapper"),("候选","bool/result","predicate"),("不等价处","dict投影不是ROS Topic","DTO映射也非消息总线运行")), normal="组合现有known-vector、field-freeze和candidate测试的结果时分列描述，不把它们写成单一端到端用例。", break_exp="把quality门删除，预期 `test_bad_quality_is_not_saved` 或新增候选负测变红；恢复并diff。"),
u(title="D05只读合同与证据门", plain="全绿只能放行被测合同，不能自动升级R-PROTO。", actual="本次fresh：Ubuntu 24.04、Python3.12.3；44/44，0.030s，failure/error/skip=0，exit0=M；静态14文件/issues0/write_paths0=S；compileall exit0=S。", proves="参考副本在记录环境下的Fallback合同、已覆盖拒绝路径和静态范围成立。", not_proves="modpoll/mbpoll不可用；未启动PyModbus/Simulator，未保存真实请求响应；真实Modbus、PLC、ROS均P/N。", progression="测试raw → 静态raw → 能力矩阵 → R-PROTO三证 → partial/P", diagram=gate("d05u10","D05单元10 D05证据门","Gate A绿色不颁发真实协议证书",(("g","Fallback M","44/44总基线","Modbus子集6"),("b","静态 S","14 files/issues=0","write paths=0"),("o","R-PROTO","版本+启动+收发","当前P"),("p","生产/ROS","PLC=N；ROS=P","不得越级")),"❌ Dictionary 72.5 = 已运行Modbus TCP","最诚实结论：只读合同M/S，runtime P"),
code=("def has_r_proto(evidence: dict[str, bool]) -> bool:","    required = ('version', 'server_start', 'raw_read', 'exit_zero')","    return all(evidence.get(key, False) for key in required)","current = {'version': False, 'server_start': False, 'raw_read': False, 'exit_zero': False}","assert has_r_proto(current) is False"),
why=("真实协议门单独定义。","冻结四份最小原始证据。","缺任一项都失败关闭。","当前事实显式全False。","断言P不能被Fallback绿灯覆盖。"),
wrong=("把M/S混入会越级。","少启动或raw会只证明工具存在。","用any会一项存在就假绿。","手填True是证据造假。","删断言会失去防越级红灯。"),
simple="44/44与静态0分别登记M/S，同时写R-PROTO=P。", simple_take="证据等级由观察对象决定，不由绿色数量决定。", medium="将真实补验要求拆成版本、server启动、固定只读请求/响应、退出码和时间/hash。", medium_take="R-PROTO需要可复现的运行链，而不是安装截图。", hard="即使localhost Simulator补成R-PROTO，也不能写生产PLC集成或IEC合规；更不能替代ROS Topic。", hard_take="真实本地协议、生产硬件和ROS是三个不同观察面。", principles=("44是当前fresh W07总数，不沿用旧41。","skip必须为0才可完整陈述44项。","静态0只覆盖脚本检查范围。","R-PROTO缺原始收发就保持P。","生产PLC保持N。"), java_rows=(("证据对象","dict/dataclass","record"),("全合取","all","Stream.allMatch"),("哈希","hashlib","MessageDigest"),("不等价处","断言False不产生R证据","JUnit绿色也不证明Socket链")), normal="保存44项raw、静态输出、compileall退出码并写限制；核对modpoll/mbpoll缺失与无真实server。", break_exp="把门从all改any并只填version=True，预期防越级测试变红；恢复all、diff、重跑。")
]


D06 = [
u(title="Adapter、Gateway与依赖方向", plain="业务依赖统一端口，协议库只能待在边缘。", actual="参考源码含MQTT/OPC UA/Modbus三个归一化Adapter、EquipmentGateway与统一WorkstationStatus；44项Fallback测试通过。", proves="三个内存输入形状可进入同一领域类型（M），业务核心不导入外部协议库（S）。", not_proves="没有运行Mosquitto、OPC UA Server、Modbus Simulator，也没有验证真实Adapter库替换。", progression="协议输入 → 只读Adapter → 领域端口 → Gateway → 业务", diagram=layers("d06u1","D06单元1 Ports与Adapters","依赖箭头朝向领域抽象",(("外部","MQTT/OPC UA/Modbus","运行P"),("Adapters","normalize only","Fallback M"),("Domain","11字段Status","无协议地址"),("Business","Gateway/candidate","无写PLC")),"❌ InspectionService直接看NodeId/register/topic","库替换只影响Adapter，不改业务门"),
code=("from typing import Protocol","class StatusSourcePort(Protocol):","    def read_status(self, station_id: str):","        ...","class EquipmentGateway:","    def __init__(self, source: StatusSourcePort):","        self._source = source"),
why=("结构化子类型来自标准库。","定义业务所需最小端口。","只接收可信station_id。","协议实现细节留给Adapter。","Gateway依赖抽象。","构造器注入便于Fake测试。","只保存端口，不判断协议类。"),
wrong=("直接导入库会耦合核心。","通用execute会扩大能力。","传host/NodeId会泄漏协议。","删占位则Protocol不完整。","Gateway导入Paho会反转依赖。","全局单例难隔离测试。","dynamic_cast式分支破坏等价。"),
simple="Fake StatusSourcePort返回station-A，Gateway只看WorkstationStatus。", simple_take="端口定义业务需要，而不是复制协议能力。", medium="MQTT库升级，只修改MqttStatusAdapter；freshness和candidate测试不变。", medium_take="依赖倒置让外部波动止于边界。", hard="按source_protocol给Modbus跳过quality门会破坏等价性；差异若必要应进入版本化策略，不散落业务。", hard_take="协议来源用于审计，不应成为安全旁路。", principles=("核心依赖抽象端口。","端口不含工业写能力。","业务不接触Topic/NodeId/Register。","Fake通过只记M。"), java_rows=(("Port","Protocol","interface"),("注入","constructor arg","constructor injection"),("Adapter","concrete class","final class"),("不等价处","结构类型不自动运行校验","interface不证明外部库运行")), normal="运行三Adapter正常化相关测试，记录每条测试名和M限制。", break_exp="在Gateway中按source_protocol跳过quality，预期协议等价/quality负测红；恢复并diff。"),
u(title="固定11字段WorkstationStatus", plain="跨协议唯一语言必须精确到字段、类型、时间与枚举。", actual="field freeze、round-trip、缺字段、坏schema/station、bool/负sequence、naive/倒退时间、坏枚举、温度边界、新鲜度等10项合同测试通过。", proves="冻结11字段及当前测试覆盖的不变量为M。", not_proves="不证明JSON Schema引擎、ROS msg IDL、跨语言序列化或长期schema演进。", progression="字段集合 → 构造校验 → 时间 → 枚举/finite → round-trip", diagram=compare("d06u2","D06单元2 11字段合同","统一合同由四组不变量共同成立",(("b","身份","schema/station/event","缺失拒绝"),("g","顺序","sequence≥0","bool拒绝"),("o","时间","source≤received","aware UTC"),("p","领域","state/quality/temp","枚举+finite")),"禁止增加temp/status/protocol别名","实测合同10项M；ROS消息P"),
code=("FIELDS = ('schema_version', 'station_id', 'event_id', 'sequence',","          'source_timestamp', 'received_timestamp', 'operating_state',","          'alarm_code', 'temperature_c', 'quality', 'source_protocol')","def exact_fields(payload: dict[str, object]) -> bool:","    return tuple(payload.keys()) == FIELDS"),
why=("冻结字段顺序第一段。","继续冻结时间与状态字段。","关闭恰好11个字段。","精确集合判定独立可测。","别名、缺失和多余都失败。"),
wrong=("漏身份会丢幂等。","合并时间会丢证据。","多别名会分裂消费者。","只检查subset会接受漂移。","用set会丢字段顺序契约。"),
simple="合法11字段round-trip后与原对象相等。", simple_take="稳定合同要能往返且不丢语义。", medium="sequence=True必须拒绝，因为Python bool是int子类。", medium_take="跨语言迁移要关注类型系统不等价。", hard="要升级2.0时先ADR、迁移器和消费者红测；本周冻结1.0，不静默加别名。", hard_take="schema演进是受控迁移，不是兼容字段堆积。", principles=("字段恰好11个。","event_id与sequence职责不同。","source与received时间都保留。","NaN/Inf先拒绝。","未知枚举不默认GOOD。"), java_rows=(("不可变值","frozen dataclass","record"),("UTC时间","aware datetime","Instant"),("finite","math.isfinite","Double.isFinite"),("不等价处","bool是int子类","boolean不是long")), normal="运行test_contracts全套，保存10个测试名和总raw。", break_exp="给FIELDS追加temp别名，预期freeze/round-trip测试红；恢复并diff。"),
u(title="三协议领域等价", plain="都能打印JSON不叫等价，身份、时序、质量和错误语义才叫等价。", actual="MQTT/OPC UA/Modbus各有正常化测试；MQTT覆盖Topic/QoS/retained/LWT，OPC UA覆盖Good/Bad和缺节点，Modbus覆盖已知向量/缺寄存器。", proves="各Fallback Adapter的指定输入/输出与失败路径为M。", not_proves="没有一个fresh测试用同一事实同时比较三Adapter全部领域字段；真实协议互操作与统一错误码仍P/部分S。", progression="不同输入形状 → 统一字段 → 同事实比较 → 统一错误 → 不同行为仅审计", diagram=flow("d06u3","D06单元3 三协议归一化","三条协议路径在领域边界汇合",(("b","MQTT","topic+JSON","Fallback M"),("g","OPC UA","Node snapshot","Fallback M"),("o","Modbus","register map","Fallback M"),("p","Domain","11字段+错误","端到端比较P")),"LWT/断线不等于设备STOPPED","真实Broker/Server/Simulator均P"),
code=("def same_fact(left, right) -> bool:","    ignored = {'source_protocol'}","    left_data = {k: v for k, v in left.items() if k not in ignored}","    right_data = {k: v for k, v in right.items() if k not in ignored}","    return left_data == right_data"),
why=("显式定义领域比较。","只忽略审计来源。","保留身份/时间/质量等全部字段。","两侧用同一规则。","精确比较领域事实。"),
wrong=("只比温度会漏风险。","忽略quality会接受坏数据。","忽略太多字段会假等价。","两边不同规则会偏置。","直接比source会把协议差异误判。"),
simple="同一station-A事实除source_protocol外字段相同，才算等价。", simple_take="等价标准来自领域语义，不是输出格式。", medium="MQTT retained旧消息与Modbus timeout都不调度，但错误码可不同且必须稳定。", medium_take="相同安全后果不要求抹平所有故障原因。", hard="LWT连接丢失只能证明客户端连接异常，不能构造STOPPED或safe state。", hard_take="通信状态不能冒充物理设备状态。", principles=("比较全部领域关键字段。","source_protocol只用于审计。","断线映射来源不可用，不映射设备故障。","当前缺三Adapter同事实专测，保持P。"), java_rows=(("等价比较","dict过滤","record comparator"),("Adapter","class","interface implementation"),("错误映射","Enum/result","sealed result"),("不等价处","各自单测非端到端比较","Jackson JSON相同也非领域等价")), normal="运行三组现有Adapter测试并分列，不声称已有跨三者同事实assert。", break_exp="在same_fact中再忽略quality，加入GOOD/BAD对比应红；恢复。"),
u(title="Schema、幂等、顺序、新鲜度与质量门", plain="只有通过所有门的消息才有资格改变最新状态。", actual="fresh测试验证accepted保存审计、stale不保存、BAD不保存、duplicate/out-of-order不重触发；MQTT retained旧消息仍STALE。", proves="单线程InMemory Gateway的门序和受测副作用为M。", not_proves="不证明并发原子性、数据库事务、跨进程幂等、future decision枚举或崩溃恢复。", progression="构造合同 → event幂等 → sequence顺序 → freshness → quality → save/commit", diagram=flow("d06u4","D06单元4 Gateway门序","拒绝消息不能污染未来合法判断",(("b","合同","11字段","构造期"),("g","幂等/顺序","event+sequence","重复拒绝"),("o","时间/质量","fresh+GOOD","失败不保存"),("p","提交","save+commit+audit","最后发生")),"禁止先commit再判stale/BAD","实测单线程M；并发/事务P"),
code=("decision = idempotency.classify(status)","if decision is not ACCEPTED:","    return reject(decision)","if not status.is_fresh(now, max_age):", "    return reject(STALE)","if status.quality != 'GOOD':", "    return reject(BAD_QUALITY)","repository.save(status)","idempotency.commit(status)"),
why=("先只读分类，不改变门状态。","重复/乱序立即分支。","拒绝路径不保存。","新鲜度在提交前。","旧数据失败关闭。","质量独立检查。","BAD/UNCERTAIN不保存。","所有门过后才写Repository。","最后提交event和sequence。"),
wrong=("classify若提交会污染状态。","用==字符串易漂移。","继续会重复触发候选。","保存后判断会半提交。","刷新时间会伪造新鲜。","省略会使用坏数据。","默认GOOD会失败开放。","提前save污染最新状态。","提前commit会阻塞修复消息。"),
simple="第一条GOOD/fresh ALARM被ACCEPTED并保存。", simple_take="正常路径也要证明保存和审计同时发生。", medium="同event重复为DUPLICATE；新event但sequence倒退为OUT_OF_ORDER，两者不重触发。", medium_take="幂等身份与顺序是两道不同门。", hard="线程43与44并发时，无锁dict可能后写43覆盖44；当前单线程M不能外推并发正确。", hard_take="检查+保存+commit需要真实事务或串行消费边界。", principles=("拒绝消息不提交idempotency。","future/stale分开。","quality门在save之前。","单线程测试不证明并发原子。"), java_rows=(("事件集合","set","HashSet"),("站点序列","dict","Map"),("事务","lock/DB transaction","@Transactional/compare update"),("不等价处","InMemory无并发保证","ConcurrentHashMap也不自动原子组合")), normal="运行accepted/stale/BAD/duplicate-out-of-order/retained测试，逐项观察repository与decision。", break_exp="把commit移动到freshness之前，预期“stale后同sequence合法消息”新增测试红；恢复顺序并diff。"),
u(title="Repository、Audit、PostgreSQL与ROS证据分层", plain="写了真实JSONL文件，也不能说Broker、数据库或ROS跑通。", actual="JSONL临时目录测试写出1行合法对象（M）；Postgres Adapter用Fake Connection验证SQL含ON CONFLICT并commit一次（M）；ROS Projection只比较字段集合（M/S）。", proves="本地文件格式、Fake DB调用契约和纯字段投影的观察面成立。", not_proves="psql存在但未连接数据库；没有真实SQL查询、ROS publisher/subscriber或W07 topic；PostgreSQL真实连接=可选P，R-ROS=P。", progression="accepted状态库 → rejected审计 → Fake DB调用 → ROS纯投影 → 真实运行分账", diagram=layers("d06u5","D06单元5 证据分层","同一数据经过不同端口，证据不能串级",(("Repository","InMemory save/latest","M"),("Audit","JSONL真实文件","M但非协议"),("PostgreSQL","Fake connection/SQL","M；连接P"),("ROS Projection","dict字段投影","M/S；Topic P")),"❌ JSONL=rosbag2；Fake DB=PostgreSQL集成","证据等级由被观察系统边界决定"),
code=("class StatusRepository(Protocol):","    def save(self, status) -> None:","        ...","class AuditSink(Protocol):","    def record(self, event) -> None:","        ..."),
why=("状态保存端口独立。","只保存accepted领域状态。","真实Adapter由外部注入。","审计端口单独定义。","rejected也能留下决策。","不把审计写进状态表。"),
wrong=("合并端口会让拒绝消息污染状态。","save返回候选会职责混乱。","核心导入驱动会耦合。","没有Audit端口会丢拒绝原因。","审计失败若静默会失去可追溯。","同表乱写难定义事务。"),
simple="ACCEPTED进入InMemory Repository并写审计；STALE只审计不保存。", simple_take="状态真相与决策证据职责不同。", medium="Fake Connection捕获SQL与commit，只证明调用合同M，不是psql真实连接。", medium_take="测试替身要按它替代的观察面命名。", hard="Repository成功但Audit失败时要选事务/outbox/fail-closed；当前实现未模拟Audit失败，保持P。", hard_take="分布式一致性不能由两个内存对象宣称解决。", principles=("Repository与Audit分离。","JSONL不是rosbag2。","Fake DB不是PostgreSQL真实连接。","纯ROS投影不是R-ROS。","PostgreSQL可选，不阻塞Gate A。"), java_rows=(("Repository","Protocol","Repository interface"),("审计","AuditSink","AuditPort"),("Fake DB","duck typed connection","Mockito/DataSource fake"),("不等价处","commit计数非真实事务","Mockito verify非PostgreSQL运行")), normal="运行JSONL、Fake Postgres、ROS Projection测试，表中分别写M及限制。", break_exp="把STALЕ也保存后再审计，预期stale-not-saved测试红；恢复。Audit故障实验未实现时写P。"),
u(title="巡检候选、批准与W06导航边界", plain="告警只生成提案；workstation_id过门后才可能交给W06。", actual="W07 fresh测试只验证ALARM产生 `inspection_candidate=True`、正常状态False。参考W07源码没有InspectionProposal、批准门、W05/W06 readiness或NavigationRequest。", proves="候选判定为M。", not_proves="提案、HITL批准、可信Catalog、navigate_to Action、终态映射和跨周运行均P/S；不得写成端到端链已验证。", progression="accepted告警 → candidate → proposal → approval/readiness → workstation_id → W06", diagram=flow("d06u6","D06单元6 告警到导航","候选与导航之间必须保留授权断点",(("b","Gateway","candidate=M","无动作"),("g","Proposal","station+event","当前P"),("o","Approval","HITL/W05/W06","当前P"),("p","navigate_to","workstation_id only","Nav2=P")),"❌ 告警直发Pose、/cmd_vel或恢复生产","W07仅候选M；跨周链不可越级"),
code=("def navigation_request(proposal, approved, ready, catalog):","    if proposal is None or not approved:","        return None","    if not ready or proposal.station_id not in catalog:","        return None","    return {'workstation_id': proposal.station_id}"),
why=("把导航请求收敛为纯门。","候选缺失或未批准停止。","失败不产生请求对象。","readiness和目录同时检查。","未知站点失败关闭。","输出只有可信station_id。"),
wrong=("函数若接受Pose会越权。","用or会绕过批准。","返回空Pose可能仍被发送。","拆散门会出现旁路。","默认插入站点会污染Catalog。","附x/y/yaw让Agent构造目标。"),
simple="ALARM的accepted结果只得到candidate=True。", simple_take="候选是需要审议的数据，不是控制命令。", medium="未批准或未知站点返回None；这是教学锚点，当前W07参考未实测，标P。", medium_take="跨组件门必须按证据主体分账。", hard="即使Goal accepted，也不能写业务SUCCEEDED；必须等待匹配Goal的Action Result。cancel请求也不是物理E-stop。", hard_take="请求、接受、反馈和终态是不同事实。", principles=("candidate不等于proposal。","proposal不等于NavigationRequest。","请求只含workstation_id。","Pose来自可信Catalog。","W06真实Action仍P。"), java_rows=(("可选提案","None/value","Optional"),("授权策略","pure function","Policy service"),("可信目录","dict","Map/Repository"),("不等价处","锚点未在W07 fresh测试运行","Optional不证明Nav2执行")), normal="只运行现有candidate正反测试并标M；为其余门建立P清单，不拼成端到端通过。", break_exp="让未批准也返回请求，预期新增approval负测红；恢复。现有参考无此测试时明确写“需新增”。"),
u(title="端到端故障矩阵与四观察点", plain="失败不是“抛了异常”，而是系统没有错误行动并留下可解释证据。", actual="现有测试观察stale/BAD不保存、duplicate/out-of-order不重触发、远程host/缺节点/缺寄存器拒绝、Agent writes拒绝。未注入真实Broker/Server/Simulator断线或Audit失败。", proves="受测Fallback失败路径的部分决策和Repository副作用为M。", not_proves="并非九类端到端矩阵；proposal/navigation观察点在W07源码不存在，断线、重试和outbox为P。", progression="注入故障 → 决策码 → repository → audit → proposal → navigation", diagram=gate("d06u7","D06单元7 故障四观察点","每个故障都要证明不会行动",(("b","Repository","updated=false","部分实测M"),("g","Audit","written=true","部分实测M"),("o","Proposal","created=false","当前P"),("p","Navigation","requested=false","当前P")),"禁止把“异常已抛出”当端到端安全","真实断线矩阵与审计故障仍P"),
code=("def safely_failed(obs) -> bool:","    return (","        not obs.repository_updated","        and obs.audit_written","        and not obs.proposal_created","        and not obs.navigation_requested",")"),
why=("统一安全失败判定。","多项合取开始。","失败不污染最新状态。","失败必须可追溯。","失败不产生提案。","失败不请求导航。","关闭完整布尔表达式。"),
wrong=("只断言错误码会漏副作用。","使用any会一项满足就假绿。","更新旧状态可能触发后续业务。","无审计无法解释。","残留proposal会被重用。","导航旁路最危险。","括号缺失导致语法失败。"),
simple="STALE：decision=STALE、repository=None；现有测试实际覆盖。", simple_take="失败要观察状态没有变化。", medium="九类矩阵每行都应检查四观察点，但当前proposal/navigation缺实现，因此只能列计划P。", medium_take="矩阵列出的场景不等于已运行场景。", hard="Repository保存成功而Audit失败：采用事务/outbox/fail-closed之一并写故障测试；不能默默生成候选。", hard_take="可追溯性失败必须阻断危险后续。", principles=("至少观察Repository/Audit/Proposal/Navigation。","断线不等于设备STOPPED。","旧候选不可复用。","Audit失败策略需显式。","当前仅部分M，不能写九类全过。"), java_rows=(("观察对象","dataclass","record"),("参数化矩阵","subTest","JUnit parameterized"),("Spy/Fake","fake counters","Mockito/fake"),("不等价处","部分测试非端到端","verify也不证明真实外部进程")), normal="从现有测试逐条标出实际观察点；未断言的列写P，不用推断补绿。", break_exp="让stale仍保存，预期test_stale_status_is_not_saved红；恢复并diff。另设计Audit失败测试为后续P。"),
u(title="Gate A历史基线与fresh基线", plain="门禁数字必须绑定版本；41变44后不能偷偷改成112。", actual="历史终审冻结：W05 32+W06 24+W07 41+跨周12=109，静态0；本次仅fresh重跑W07得到44/44和静态0，未重跑其他三组。", proves="历史报告中的109是已记录基线；当前W07副本44项在本机可运行。", not_proves="不能仅用44替换41后声称新的Phase3总数112，更不能声称W05/W06/跨周当前也已fresh。", progression="识别基线版本 → 核对分项 → fresh范围 → 不擅改总数 → 保存hash", diagram=gate("d06u8","D06单元8 Gate A账本","历史门禁与当前fresh必须分两列",(("b","历史W05/W06","32+24","报告M"),("g","历史W07/跨周","41+12","总109"),("o","当前fresh W07","44/44","仅本组"),("p","当前总门","不可直接写112","需全量重跑")),"❌ 用新44替旧41后口算新总数","Gate A是分项精确门，不是大于阈值"),
code=("HISTORICAL = {'w05': 32, 'w06': 24, 'w07': 41, 'cross': 12}","assert sum(HISTORICAL.values()) == 109","fresh = {'w07': 44}","def current_total_ready(parts: dict[str, int]) -> bool:","    return set(parts) == set(HISTORICAL)","assert current_total_ready(fresh) is False"),
why=("保留历史分项与版本语义。","核对冻结总数。","fresh只写实际重跑范围。","定义当前总门完整性。","四个分项缺一不可。","防止单项fresh冒充全量。"),
wrong=("直接改w07会篡改历史。","只写109看不出缺哪组。","填未跑数字是造假。","用sum阈值会掩盖缺组。","subset会错误通过。","删除断言会诱发112假结论。"),
simple="引用历史109时明确“终审报告记录”，不写本轮fresh。", simple_take="历史证据可以引用，但必须保留来源。", medium="本轮只写W07=44、static=0；其他三组没有fresh raw。", medium_take="fresh是观察范围，不是形容词。", hard="测试增加3项后要升级Gate A：冻结新版本、重跑W05/W06/W07/跨周、更新分项与hash，不能只换总数。", hard_take="验收账本要可版本化重建。", principles=("历史109保持原值。","当前fresh W07为44。","未重跑分项不填当前值。","总门要求分项齐全。","测试数量不代表真实集成。"), java_rows=(("不可变账本","dict/Mapping","Map.copyOf/record"),("精确键集","set equality","keySet.equals"),("版本记录","metadata/hash","record+MessageDigest"),("不等价处","44不是112的充分条件","JUnit总数不能替代分项来源")), normal="并列保存历史报告路径与本次44项raw，明确两个时间/主体。", break_exp="令 `current_total_ready` 接受subset，fresh只有w07也会True，预期防越级断言红；恢复。"),
u(title="Gate B真实运行矩阵与partial/P", plain="Gate B是全合取，任何P都不能被M/S总分平均掉。", actual="当前工具中mosquitto、mosquitto_pub、psql、ros2存在，但opcua-client/modpoll/mbpoll不存在；ROS graph仅fake_robot/rosbag2_recorder及基础topics，无W07协议/网关节点。", proves="仅证明工具入口和当前graph观察结果；没有W07 live链。", not_proves="不证明Broker收发、OPC UA、Modbus、数据库连接、WorkstationStatus ROS Topic、W05/W06运行门槛或生产设备。W07 fresh只动态证明Policy枚举拒绝工业写（M）；写路径常量为S，/cmd_vel未被本轮测试，部署graph仍P。", progression="列运行项 → 每项绑定raw → 全合取 → 安全硬失败 → partial/P", diagram=compare("d06u9","D06单元9 Gate B运行矩阵","工具存在不是运行闭环",(("b","R-PROTO","MQTT或OPC UA","当前P"),("g","R-ROS","Status实际Topic","当前P"),("o","W05/W06","传感器/Nav2","当前P"),("p","安全边界","工业写=M/S","cmd_vel=S/P")),"任一运行项P → Gate B pending","当前graph无W07节点/话题"),
code=("def gate_b(e) -> bool:","    required = ('w05_runtime', 'w06_runtime', 'mqtt_or_opcua', 'status_ros')","    runtime_ok = all(e.get(name) == 'R' and e.get(name + '_raw_hash') for name in required)","    policy_ok = e.get('write_policy_level') in {'M', 'R'} and bool(e.get('write_policy_raw_hash'))","    deployment_ok = e.get('deployment_graph_level') == 'R' and bool(e.get('deployment_graph_raw_hash'))","    return runtime_ok and policy_ok and deployment_ok"),
why=("双门槛谓词独立。","冻结四个运行观察面。","每项既要R标签也要raw hash。","工业写边界要求动态策略证据与hash。","部署graph必须是R且带raw hash，不能只信手填0。","运行、Policy和部署全合取。"),
wrong=("用总分会平均硬失败。","漏W05/W06会被W07替代。","裸字符串R或裸数字0会假绿。","手写常量S不能冒充动态Policy。","cmd_vel无fresh且没有graph raw时必须P。","or会一项绿色就放行。"),
simple="mosquitto可执行文件存在，只记工具可用；没有pub/sub raw，R-PROTO仍P。", simple_take="安装证明与行为证明要分开。", medium="ROS graph没有W07节点/话题，纯projection测试不能升级R-ROS；当前graph也未证明完整部署的/cmd_vel路径为零。", medium_take="同一技术栈也要看具体运行对象和证据附件。", hard="即使Modbus localhost未来R-PROTO，阶段清单要求MQTT或OPC UA，且W05/W06/R-ROS仍不可替代。", hard_take="门禁项目之间没有证据代数捷径。", principles=("Gate B全合取。","标签必须绑定raw hash。","Modbus不能替清单要求的MQTT/OPC UA。","Policy负测M、写路径常量S、部署graph P分账。","当前Phase3=partial/P。"), java_rows=(("全合取","all","Stream.allMatch"),("证据附件","raw hash字段","record+MessageDigest"),("硬失败","early false","ValidationResult"),("不等价处","手填0不证明部署","Java predicate也不验证外部事实")), normal="保存工具查询和graph raw，逐项填P；Policy负测与静态常量分别记M/S，/cmd_vel部署保持P。", break_exp="删除raw_hash要求并只填裸数字0，预期防假绿测试红；恢复hash和graph门。"),
u(title="D06综合裁决、英语Demo与停止线", plain="最可信的Demo会主动展示红灯，并在范围内停止。", actual="导师已完成参考副本fresh44、静态与compileall；英语任务卡本地播放/字幕、3～5分钟Demo、100～140词日志均未执行。", proves="教学材料和参考合同可对账；英语输出结构已定义。", not_proves="不证明学习者独立180分钟重建、英语表达、真实工业链、Phase3通过或生产经验。", progression="Problem → Design → Evidence → Failure → Limitation → Next/Stop", diagram=flow("d06u10","D06单元10 最终裁决","从证据到结论必须经过限制门",(("b","Problem","跨协议只读链","边界明确"),("g","Evidence","44 M + static S","主体=参考"),("o","Limitation","R-PROTO/R-ROS=P","Gate B红"),("p","Decision","Phase3 partial/P","停止扩项")),"禁止说已完整集成或生产可用","英文也必须说清what remains pending"),
code=("def final_status(gate_a: bool, gate_b: bool) -> str:","    if not gate_a:","        return 'blocked'","    if not gate_b:","        return 'partial/P'","    return 'passed'"),
why=("最终裁决只接门结果。","Gate A失败先阻断。","不给部分完成漂亮标签。","Gate B缺口显式返回。","partial/P是诚实状态。","只有双门全过才passed。"),
wrong=("直接读总分会越级。","跳过会让合同红仍继续。","返回partial会模糊硬失败。","省略会把P当成功。","写almost passed会丢标准。","gate_a or gate_b会假放行。"),
simple="Gate A历史M/S绿、Gate B P，输出partial/P。", simple_take="总状态必须与最弱硬门一致。", medium="英文Demo说：Fallback contracts passed; live protocol and ROS evidence remain pending。", medium_take="主动说明限制是工程可信度，不是示弱。", hard="学习者没有raw时，不能复制导师44项结果当个人成绩；独立重建与AI使用记录另记P。", hard_take="教材可执行、参考实现和个人能力是三本账。", principles=("Gate A不等于Gate B。","参考结果不冒充学习者结果。","英语输出未做就写P。","不连接生产OT。","达到停止线后保存hash并结束。"), java_rows=(("状态枚举","str/Enum","enum"),("裁决函数","pure function","policy method"),("不可变报告","dataclass","record"),("不等价处","模板不证明口述完成","DTO不证明独立表达")), normal="用(A=True,B=False)确认partial/P，写3～5分钟Demo时包含44、M/S/P与当前graph限制。", break_exp="把第二个分支删除，预期(A=True,B=False)错误返回passed，状态测试红；恢复。英语未实际完成时不伪造PASS。")
]


def header(day: str, theme: str, paired: str) -> str:
    return f'''# W07_{day} 导师逐单元指导版（Java工程师迁移工业协议 · 大白话 + 实测对账）

> **配套文档**：{paired}、三向迁移版详细教程、YouTube双轨英语任务卡、W07终审报告与参考实现。  
> **指导方式**：先区分协议事实、Fallback合同、静态边界和真实运行；再用逐行代码、失败实验和视觉摘要形成判断。  
> **学员画像**：有Java/Python工程经验，正在迁移C++17、Ubuntu、ROS 2与工业只读网关。  
> **硬性规则**：Agent工业写路径为0；不扫描或连接未知PLC；Fake/静态/工具存在不冒充真实协议、ROS或生产验收。  
> **今日主题**：{theme}

---

## 0. 本机实测情况说明（诚实声明，先看这里）

### 0.1 证据主体与环境

```text
环境：WSL2 Ubuntu 24.04
Python：3.12.3
记录日期：2026-08-10（Asia/Shanghai）
工作目录：W07参考代码_静态与Fallback已验证（共享只读副本）
证据主体：指导者对参考副本的环境对账
```

> 该结果只证明参考实现能在记录环境中运行，不证明学员能够在关闭 AI 的条件下独立重建。

### 0.2 fresh命令与原始结论

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p "test_*.py" -v
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_static.py
PYTHONPYCACHEPREFIX=/tmp/w07_d56_pycache python3 -m compileall -q industrial_gateway tests scripts
```

- 单元测试：Ran 44 tests in 0.030s；failure=0、error=0、skip=0、exit 0，记M。
- 静态门：python_files=14、agent_industrial_write_paths=0、static_issues=0、exit 0，记S。
- compileall：exit 0，记S；只证明Python语法/字节码编译面。
- 当前工具：`mosquitto`、`mosquitto_pub`、`psql`、`ros2`存在；`opcua-client`、`modpoll`、`mbpoll`不存在。工具存在不等于链路运行。
- 当前ROS graph（2026-08-10T22:04:48+08:00）：仅见与W07无关的fake_robot/rosbag2_recorder及parameter_events/rosout；无W07协议或Gateway ROS节点/话题。

### 0.3 证据边界

| 观察面 | 当前等级 | 能证明 | 不能证明 |
|---|---:|---|---|
| 44项标准库测试 | M | Fallback合同和受测失败路径 | Broker/Server/Simulator/PLC |
| 静态14文件、issues=0 | S | 检查范围内字段/Topic/写面 | 网络隔离或生产安全认证 |
| compileall | S | Python文件可编译 | 业务正确或外部链路 |
| Modbus字典寄存器 | M | 固定向量/缺失/范围/枚举 | Modbus TCP请求响应 |
| MQTT/OPC UA Fallback | M | 纯输入归一化与策略 | 真实Broker/Server |
| JSONL/Fake DB/ROS投影 | M/S | 文件格式、调用合同、字段映射 | PostgreSQL连接、ROS Topic |
| 本地真实协议 | P | 尚无raw | 不得写R-PROTO |
| ROS W07状态链 | P | 当前graph无W07链 | 不得写R-ROS |
| 生产PLC/OT | N | 本轮明确不连接 | 不得写生产经验 |

### 0.4 今日裁决

参考副本的Fallback合同为M、静态边界为S；所有真实协议、W07 ROS链和生产OT仍为P/N。任何“44项全绿”“工具已安装”或“JSONL真实写盘”都不能升级这些观察面。

---
'''


def quick(day: str) -> str:
    if day == "D05":
        theme = "Modbus只读合同与工业网络安全"
        facts = "Fallback 44/44=M（其中Modbus测试6项）；static/compileall=S；R-PROTO=P；PLC=N"
        risks = (("远程/未知PLC","精确loopback + normalize入口拒绝","M/S；真实Client门P"),("错误地址","受控map + 缺寄存器拒绝","部分M；真实异常P"),("错字序","固定72.5向量","一条M；组合P"),("写能力泄漏","无write API + Agent策略拒绝","M/S"))
        rules = ["文档地址与PDU offset必须带来源/修订。","byte order、word order、signedness、scale分别冻结。","完整快照不自动等于设备原子快照。","localhost-only、read-only、Zone/Conduit缺一不可。","M/S不能升级R-PROTO。"]
        errors = ["把Dictionary寄存器写成Modbus TCP已运行","遇Illegal Address自动±1","数值合理就忽略固定向量","把Holding Register协议能力写成Agent写权限"]
        questions = ["当前哪6个Modbus测试真正观察了什么？","为什么72.5不能证明word order全面正确？","缺101与撕裂读取有何差别？","R-PROTO最少要保存哪四类raw？"]
        pending = "真实Simulator版本/启动/请求响应；MBAP/PDU解析；timeout/异常/重试；设备原子性；网络分区部署；ROS/PLC。"
    else:
        theme = "工业链路集成与Phase 3双门槛"
        facts = "历史Gate A=109 M/S；本轮fresh仅W07=44；Gate B=P；Phase3=partial/P"
        risks = (("协议泄漏","Adapter→11字段Domain","M/S"),("拒绝后仍行动","Repository/Audit/Proposal/Nav四观察点","部分M；跨周P"),("证据混层","JSONL/Fake DB/ROS投影分账","M/S；runtime P"),("硬门被平均","Gate B全合取","当前P"))
        rules = ["三协议等价要比较领域语义，不只JSON。","拒绝消息不保存、不commit、不调度。","candidate、proposal、navigation request逐层分开。","历史109与fresh44分账。","Gate B任一P则Phase3保持partial/P。"]
        errors = ["把44替换41后直接写112","把mosquitto存在写成MQTT闭环","把ROS字段dict写成Topic已发布","把ALARM candidate写成Nav2已经执行"]
        questions = ["历史109怎样分解？","为什么本轮不能宣称112 fresh？","一个故障要看哪四个副作用？","哪个raw能把WorkstationStatus升级R-ROS？"]
        pending = "三协议真实运行、W07状态ROS Topic、W05/W06运行门、跨周导航、并发事务、Audit失败、英语与个人独立重建。"
    risk_rows = "\n".join(f"| {a} | {b} | {c} |" for a,b,c in risks)
    return f'''# 速查卡：{theme}

## 1. 最诚实的证据状态

```text
{facts}
```

## 2. 核心风险与实现映射

| 风险 | 失败关闭实现 | 当前证据 |
|---|---|---|
{risk_rows}

## 3. 工程铁律

{chr(10).join(f"{i}. {v}" for i,v in enumerate(rules,1))}

## 4. 常见错误

{chr(10).join(f"- {v}" for v in errors)}

## 5. 关键命令

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p "test_*.py" -v
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_static.py
python3 -m compileall -q industrial_gateway tests scripts
```

## 6. 导师最后追问

{chr(10).join(f"{i}. {v}" for i,v in enumerate(questions,1))}

## 7. 本机实测对账

| 项目 | 结果 | 等级 |
|---|---|---:|
| unittest | 44/44，failure/error/skip=0 | M |
| static | 14 files，write_paths=0，issues=0 | S |
| compileall | exit 0 | S |
| W07真实协议 | 无raw | P |
| W07 ROS链 | 当前graph无节点/话题 | P |
| 生产OT | 未连接 | N |

## 8. 尚未证明与停止条件

尚未证明：{pending}

达到当天停止线后保存raw、文档与SHA-256；不通过加班安装协议栈或连接未知OT制造假绿色。
'''


def build(day: str, theme: str, paired: str, units: list[Unit]) -> str:
    body = header(day, theme, paired)
    body += "\n".join(unit_md(i, unit) for i, unit in enumerate(units, 1))
    body += quick(day)
    return body


def main() -> None:
    docs = {
        "W07_D05_agent_draft.md": build("D05", "Modbus只读读取、地址/字序证据与工业网络安全边界", "W07_D05_Modbus读取与工业网络安全认知", D05),
        "W07_D06_agent_draft.md": build("D06", "三协议只读集成、Gateway失败关闭与Phase 3 Gate A/B诚实验收", "W07_D06_工业链路集成与Phase_3验收", D06),
    }
    for name, content in docs.items():
        path = OUT / name
        path.write_text(content, encoding="utf-8", newline="\n")
        raw = path.read_bytes()
        print(f"{path}\tbytes={len(raw)}\tlines={content.count(chr(10))+1}\tsha256={sha256(raw).hexdigest().upper()}")


if __name__ == "__main__":
    main()
