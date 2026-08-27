from __future__ import annotations

from dataclasses import dataclass
from html import escape
from pathlib import Path


OUT = Path("/mnt/c/Users/Administrator/.codex/visualizations/2026/08/10/019fea36-8d46-7153-a742-904d87b73cd1")


@dataclass(frozen=True)
class Unit:
    title: str
    plain: str
    actual: str
    proves: str
    not_proves: str
    progression: str
    cards: tuple[tuple[str, str], ...]
    danger: str
    evidence: str
    lang: str
    code: tuple[str, ...]
    rows: tuple[tuple[str, str], ...]
    cases: tuple[tuple[str, str], ...]
    summaries: tuple[str, ...]
    java: tuple[tuple[str, str, str], ...]
    experiments: tuple[str, str]


def svg(n: int, u: Unit) -> str:
    colors = (
        ("#E6F1FB", "#185FA5", "#0C447C"),
        ("#EAF3DE", "#3B6D11", "#27500A"),
        ("#FAEEDA", "#BA7517", "#633806"),
        ("#EEEDFE", "#534AB7", "#3C3489"),
    )
    parts = [
        '<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
        f'  <title>{escape(f"W05 单元 {n} {u.title}")}</title>',
        f'  <desc>{escape(u.plain + "；" + u.danger)}</desc>',
        f'  <text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{escape(u.plain)}</text>',
    ]
    xs = (40, 196, 352, 508)
    widths = (140, 140, 140, 132)
    for i, ((name, detail), x, width, color) in enumerate(zip(u.cards, xs, widths, colors)):
        bg, stroke, heading = color
        center = x + width // 2
        parts.append(f'  <rect x="{x}" y="44" width="{width}" height="76" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>')
        parts.append(f'  <text x="{center}" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="{heading}">{escape(name)}</text>')
        parts.append(f'  <text x="{center}" y="94" text-anchor="middle" font-size="11" fill="{stroke}">{escape(detail)}</text>')
    parts.extend([
        '  <rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>',
        f'  <text x="60" y="171" font-size="12" font-weight="500" fill="#633806">❌ {escape(u.danger)}</text>',
        '  <text x="60" y="191" font-size="11" fill="#7A5A1E">失败关闭：保留原因与原始顺序，不让未知数据触发机器人任务</text>',
        '  <rect x="40" y="228" width="600" height="52" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>',
        f'  <text x="60" y="251" font-size="12" font-weight="500" fill="#3C3489">证据：{escape(u.evidence)}</text>',
        '  <text x="60" y="270" font-size="11" fill="#534AB7">Java 对照用于迁移判断，不替代 ROS、仿真或硬件运行证据</text>',
        '</svg>',
    ])
    return "\n".join(parts)


def unit_md(n: int, u: Unit, suite: str) -> str:
    code = "\n".join(u.code)
    rows = "\n".join(
        f"| {i} | `{line.replace('|', '&#124;')}` | {why} | {risk} |"
        for i, (line, (why, risk)) in enumerate(zip(u.code, u.rows), 1)
    )
    cases = []
    for label, (body, takeaway) in zip(("简单案例", "中等案例", "困难案例"), u.cases):
        cases.append(f"### {label}\n\n{body}\n\n> **这一段想教会我什么**：{takeaway}")
    sums = "\n".join(f"{i}. {v}" for i, v in enumerate(u.summaries, 1))
    java = "\n".join(f"| {concept} | {py} | {jv} |" for concept, py, jv in u.java)
    return f'''# 知识单元 {n}：{u.title}——“{u.plain}”

## {n}.0 运行验证（本机实测输出）

- **实际发生了什么**：{u.actual}
- **证明了什么**：{u.proves}
- **没有证明什么**：{u.not_proves}

本单元继承的指令级证据来自指导者对参考实现的环境对账；学习者必须在自己的分支保留命令、退出码和 raw，不能把这里的绿色结果改写成个人成绩。

## {n}.1 开篇点题

{u.progression}

> **一句话主题**：{u.plain}

{svg(n, u)}

> 这张图想钉住：{u.plain}；一旦出现图中的反例，先关闭数据 Gate，再保存可复现证据。

## {n}.2 逐行拆解

#### 本单元代码锚点

下面是**核心片段**，依赖 W05 参考实现的冻结合同；它不是完整 ROS 节点。

```{u.lang}
{code}
```

#### 逐行代码讲解

| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |
|---:|---|---|---|
{rows}

{chr(10).join(cases)}

## {n}.3 知识点总结

{sums}

## {n}.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
{java}

## {n}.5 动手实验

**实验 A｜正常或边界验证**：{u.experiments[0]}

**实验 B｜故意破坏并恢复**：{u.experiments[1]} 修改前先保存 diff，观察 `{suite}` 中对应测试变红；恢复后重跑目标测试，并用 `git diff --exit-code` 或编辑器 diff 确认没有残留改动。

---
'''


def document(day: str, theme: str, paired: str, rules: str, evidence_rows: str,
             units: tuple[Unit, ...], card: str, suite: str) -> str:
    parts = [f'''# W05-{day} 导师逐单元指导版（Java 工程师迁移 AMR 传感器工程 · 大白话 + 实测对账）

> **配套文档**：`{paired}`、W05 三向迁移详细教程、W05 英语任务卡、W05 参考实现与 W04-D07 导师版  
> **指导方式**：先用真实输出划清 R/M/S/P，再从风险倒推代码；每单元完成直觉、逐行锚点、故障注入与 Java 迁移  
> **学员画像**：熟悉 Java 工程实践，正在迁移到 C++17、Python 3.12、Ubuntu、ROS 2 Jazzy 与 AMR 传感器  
> **硬性规则**：{rules}  
> **今日主题**：{theme}

---

## 0. 本机实测情况说明（诚实声明，先看这里）

### 0.1 指导者 fresh 环境对账

```text
环境：Ubuntu 24.04（WSL），Python 3.12.3，ROS_DISTRO=jazzy
工作目录：W05_参考代码_静态与Fallback已验证
命令：python3 -m unittest discover -s tests -v
退出码：0
测试数量：32
failure：0
error：0
skip：0
unittest 内部耗时：0.004s（外层进程墙钟约 0.15s）
结论：纯标准库合同、TF、流质量、JSONL 与安全门控为 M
限制：不证明 DDS、W05 三传感器 ROS Topic、TF runtime、bag 内容或仿真器
```

```text
命令：python3 scripts/static_check.py
退出码：0
输出：python_files=12；static_issues=0
结论：冻结 Topic/Frame、Python 语法、unfinished marker 与 /cmd_vel 权限规则为 S
限制：静态 0 问题不等于运行链路通过
```

```text
命令：source /opt/ros/jazzy/setup.bash；ros2 --help；ros2 bag --help
退出码：0
输出：ROS_DISTRO=jazzy；bag 子命令含 record/info/play
结论：ROS 2 Jazzy 与 rosbag2 CLI 可调用，工具可用性为 R
限制：本次没有 W05 Camera/IMU/LiDAR 发布端，也没有 W05 bag record/info/play 内容；这些能力仍为 P
```

> 该结果只证明参考实现能在记录环境中运行，不证明学员能够在关闭 AI 的条件下独立重建。

### 0.2 当前证据总账

| 实验 | 对应单元 | 当前标签 | 结果与限制 |
|---|---:|---:|---|
{evidence_rows}

### 0.3 今日证据边界

- JSONL 是固定样本回放，只能记 `M`；它不是 rosbag2。
- `ros2 bag --help` 成功只证明 CLI 可用，不能证明录到了三类消息。
- Gazebo Harmonic、Isaac Sim、真实 Camera/IMU/LiDAR 本次均无运行证据，保持 `P`。
- 参考输出的 owner 是 `reference`；学习者的 raw、review、commit 和英语输出必须另算。
- Agent、VLM、业务 API 发布 `/cmd_vel` 的路径必须为 0；软件 Gate 不是物理急停。

---
''']
    parts.extend(unit_md(i, u, suite) for i, u in enumerate(units, 1))
    parts.append(card)
    parts.append('''

---

## 编制者自审预检

- 10 个知识单元连续；每单元完整包含 N.0～N.5。
- 每单元一个“本单元代码锚点”和一个“逐行代码讲解”四列表；锚点全部有语义行均被覆盖。
- 简单/中等/困难各 10 个，“这一段想教会我什么”共 30 次。
- Java 对照 10 组；正常/边界实验 10 个，故意破坏与恢复实验 10 个。
- 10 张 SVG 均为 680×300，含 title/desc，内部纯空白行为 0，图后点题句 10 次。
- fresh 32/32 只记 M，static issues=0 只记 S；Jazzy/rosbag2 CLI 可用记 R，但传感器 ROS/bag 内容保持 P。
- Isaac/Gazebo/真实传感器没有被越级声明；参考结果没有冒充学习者成绩。
''')
    return "\n".join(parts)


D05 = (
    Unit("时钟域、时间点与时长", "时间不是一个裸整数，先问它来自哪只钟", "32 项参考测试中的流质量合同真实通过；ROS_DISTRO=jazzy 可读取，但没有注入 /clock 跳变。", "标准库值对象和固定样本能识别基本时间字段。", "不证明 ROS Time 暂停、加速或回拨处理，也不证明设备硬件时钟同步。", "简单层分清 system 与 monotonic；中等层给序列化时间加 domain；困难层把消息年龄与进程看门狗分成两条策略。", (("System Time", "可能被校时"),("Steady Time", "适合算耗时"),("ROS Time", "可暂停回拨"),("Clock Domain", "必须进 Schema")), "把 epoch 纳秒与 monotonic 纳秒直接相减", "fallback=M；ROS Clock jump=P", "python", ("class ClockDomain(str, Enum):", "    ROS = \"ROS_TIME\"", "    SYSTEM = \"SYSTEM_TIME\"", "@dataclass(frozen=True)", "class Stamp:", "    ns: int", "    domain: ClockDomain"), (("枚举封闭可接受时钟域，避免自由字符串漂移。","删掉后错误 domain 可能静默进入计算。"),("给 ROS Time 稳定值，序列化后仍能识别。","错写 SYSTEM 会让回放 age 失真。"),("系统民用时钟单列，承认它可能跳变。","与 ROS 合并会掩盖 use_sim_time。"),("冻结数据对象，报告生成后不被原地篡改。","去掉 frozen 会让证据可变。"),("时间戳不是 int 参数，而是带语义的值对象。","只传 int 会丢域。"),("保留原始纳秒，避免早期舍入。","改成毫秒会丢精度和单位。"),("domain 与 ns 同生共死。","删除此行就无法判断能否相减。")), (("构造 ROS_TIME 的 1 秒 Stamp，只做同域比较。","先让类型承载语义，再做算术。"),("把消息 age 用 ROS Time，进程超时用 monotonic deadline。","数据时间与看门狗时间是两种风险。"),("模拟 /clock 回拨；清空窗口并记录 clock_jump，而不是 abs 差值。","时钟异常必须成为证据，不能被清洗。")), ("不同 Clock 的 time point 不可直接比较。","序列化整数必须带 domain/authority。","消息 age 与进程超时可能使用不同 Clock。","负 age 是故障信号，不取绝对值。"), (("时钟枚举","`Enum` + frozen dataclass","`enum` + record"),("单调耗时","`time.monotonic_ns()`","`System.nanoTime()`"),("差异","类型注解不自动阻止整数混算","`long` 同样不携带单位和域")), ("新增同域 Stamp，验证纳秒值不被改写，并解释为什么这仍是 M。","把 `domain` 字段删掉，预期新增的 domain 合同测试红；恢复后确认 diff 为 0。")),
    Unit("source、receive 与 now", "source 是出生时间，receive 是到站时间，now 是审查时间", "`test_good_stream_passes` 与 latency/future/stale 用例真实通过。", "固定同域样本可区分 latency、age、future 与 stale。", "不证明硬件 stamp 与接收时钟真的同步。", "简单层写 latency 公式；中等层写 age 与边界；困难层遇到硬件 Clock offset 时输出 unknown 并关闭 Gate。", (("source", "采集时刻"),("receive", "质量门收到"),("latency", "receive-source"),("age", "now-source")), "用 receive 覆盖 source，历史采集时刻永久丢失", "100ms M；硬件同步 P", "python", ("def latency_ms(source_ns: int, received_ns: int) -> float:", "    if source_ns < 0 or received_ns < source_ns:", "        raise ValueError(\"timestamps are not comparable\")", "    return (received_ns - source_ns) / 1_000_000"), (("函数名和两个参数固定公式两端。","把 now 传进来会混淆 latency 与 age。"),("先拒绝负值与时间倒置。","删除后负延迟会被当正常数值。"),("稳定错误让测试与调用方可判断。","返回 0 会伪造低延迟。"),("最后换算 ns 到 ms，并保留浮点边界。","除 1000 会错三个数量级；提前整除会截断。")), (("source=1.0s、receive=1.1s，得到 100ms。","公式必须和单位一起记。"),("now=1.5s、source=1.0s，age=500ms；它与 100ms latency 可同时成立。","低延迟不保证数据现在仍新鲜。"),("设备 Clock 与系统 Clock 无映射时不算 latency，输出 clock_domain_unknown。","无法比较时诚实 unknown 比伪造数字安全。")), ("latency 与 age 的右端时间不同。","future 与 stale 是不同原因。","同域是相减前置条件。","阈值等号行为必须由测试冻结。"), (("时间值对象","frozen dataclass","record"),("异常","`ValueError`","`IllegalArgumentException`"),("单位","字段名 `_ns`/结果 `_ms`","`Duration` 更强但反序列化仍需域")), ("直接运行 `test_latency_limit_fails` 与 `test_future_sample_fails`，写出两个 reasons。","删掉 `received_ns < source_ns` 检查，新增倒置样本，预期合同测试红。")),
    Unit("观察频率与窗口", "五个样本只有四个间隔，频率看窗口而不是数消息", "`test_good_stream_passes` 实测 `observed_hz=10.0`。", "固定 source timestamp 窗口的端点平均公式正确。", "不证明真实 Topic 长时间稳定，也不证明 callback 到达频率。", "简单层手算等间隔 10Hz；中等层加入期望频率比例；困难层识别平均频率掩盖中间长空洞。", (("N samples", "N-1 intervals"),("Window", "last-first"),("Observed Hz", "间隔数除时长"),("Expected Hz", "来自合同")), "用样本数 N 除以窗口，或把 receive 频率叫采样频率", "observed 10Hz=M；Topic hz=P", "python", ("def observed_hz(source_ns: list[int]) -> float:", "    if len(source_ns) < 2 or source_ns[-1] <= source_ns[0]:", "        return 0.0", "    return (len(source_ns) - 1) * 1_000_000_000 / (source_ns[-1] - source_ns[0])"), (("明确以 source_ns 为统计基准。","改用 received 会测到网络/调度混合值。"),("少于两点或无正时长不可判。","删除会除零或把倒序包装成频率。"),("0 是未达到 Gate 的保守值，不代表完美。","返回 expected_hz 会假绿。"),("N-1 个周期乘 ns/s 再除窗口。","用 N 会高估；单位常数错会缩放十亿倍。")), (("1.0～1.4s 五个样本手算 10Hz。","先能手算，才不会把库函数当真相。"),("期望 10Hz、min ratio 0.8，观察 7.9Hz 时关闭 Gate。","阈值属于策略而不是代码喜好。"),("整体约 10Hz 但出现 900ms 空洞，频率门与 max-gap 门同时保留。","平均值不能覆盖最坏等待时间。")), ("频率必须声明 timestamp basis。","窗口至少两个有序 source stamp。","平均频率与最大 gap 分账。","期待值与容差来自消费者需求。"), (("窗口集合","`list[int]`/deque","`List<Long>`/ArrayDeque"),("计算","显式浮点公式","先转 double 再除"),("差异","Python int 不溢出但可接受 bool","Java long 有溢出且 boxing 有成本")), ("运行 `test_good_stream_passes`，人工核算 5 样本/0.4秒=10Hz。","把 `(len-1)` 改成 `len`，预期 10Hz 断言红；恢复后 diff 为空。")),
    Unit("抖动与最大空洞", "平均准点还不够，最长一次迟到会让融合断粮", "共享实现没有独立 max-gap 字段；现有 source 顺序测试为 M，max-gap 专项仍属待补合同。", "能证明异常 source 次序会被拒绝。", "不证明 jitter、p95 或最大空洞策略已在共享实现落地。", "简单层算相邻 gap；中等层冻结 peak-to-peak 公式；困难层用 max gap 阻止平均频率假绿。", (("Period", "相邻 source 差"),("Jitter", "max-min"),("Max Gap", "最坏空洞"),("Basis", "source 或 receive")), "遇到乱序先排序或取绝对值，再把故障洗成平滑数据", "顺序异常=M；max-gap实现=P", "python", ("def max_gap_ms(source_ns: list[int]) -> float:", "    gaps = [(b - a) / 1_000_000 for a, b in zip(source_ns, source_ns[1:])]", "    if not gaps or any(gap <= 0 for gap in gaps):", "        raise ValueError(\"source time is not strictly increasing\")", "    return max(gaps)"), (("函数显式接收 source 时间序列。","名称不写 basis 会让 arrival gap 偷换概念。"),("保持原始顺序生成相邻周期。","先 sort 会抹掉 reorder 证据。"),("空窗口、零周期、负周期统一失败。","返回 0 会把缺数据伪装成稳定。"),("稳定错误便于 Gate 归因。","用 abs 会把回拨伪装成正 gap。"),("只在合同成立后取最大值。","先 max 再校验会可能抛出无意义异常。")), (("90、100、110ms 三周期，jitter=20ms、max gap=110ms。","每个指标都要写公式。"),("分别计算 source gap 与 receive gap，并用不同字段命名。","采样抖动与网络/调度抖动不能混写。"),("频率过线但 max gap 900ms，Gate 仍关闭并输出 gap_exceeded。","硬门槛不能被平均分抵消。")), ("不排序原始到达序列。","空流不是 0 jitter。","source 和 receive gap 分栏。","最大 gap 是频率的补充硬约束。"), (("相邻差分","`zip(xs,xs[1:])`","索引循环/IntStream"),("最大最小","`max/min`","summaryStatistics"),("差异","Python `min([])` 抛错","Java Optional/异常也需显式策略")), ("新增 `[0,90,190,300]ms` 的 max-gap 测试，预期 110ms。","在函数前加 `sorted(source_ns)`，用乱序样本验证测试必须变红；恢复排序删除。")),
    Unit("延迟、新鲜度与失败关闭", "低延迟的旧消息仍然是旧消息，未来消息也不是更好", "`stale`、`latency_exceeded`、`latest_sample_from_future` 三类测试均真实通过。", "固定样本下三种故障被分开记录，未知不会放行。", "不证明回放消费者 use_sim_time 配置正确。", "简单层接受阈值内；中等层冻结恰好阈值；困难层面对 Clock 未初始化或 domain mismatch 失败关闭。", (("Latency", "链路耗时"),("Freshness", "评估时年龄"),("Future", "负 age 故障"),("Fail closed", "原因非空即拒绝")), "为让回放通过而无限增大 max_age，或把 future 当新鲜", "stale/future/latency=M", "python", ("def freshness_reason(source_ns: int, now_ns: int, max_age_ms: float) -> str:", "    if now_ns < source_ns:", "        return \"future_sample\"", "    if (now_ns - source_ns) / 1_000_000 > max_age_ms:", "        return \"stale\"", "    return \"accepted\""), (("输入采集时刻、审查时刻与策略阈值。","删阈值会把策略硬编码。"),("先判未来，保留时钟异常。","换到 stale 后虽仍可能命中，但根因优先级丢失。"),("稳定 reason 让上层拒绝而不猜异常文本。","返回 accepted 会放过时钟回拨。"),("严格 `>` 冻结等于阈值可接受。","改 `>=` 会改变边界，必须先改合同测试。"),("过期独立于 latency。","删除会让历史消息触发任务。"),("只有所有检查通过才接受。","默认先 accepted 容易漏分支。")), (("age=50ms、阈值300ms，accepted。","正常路径也要明确时钟域。"),("age 恰好 300ms，按本文合同接受；300.000001ms 拒绝。","边界语义必须可执行。"),("bag 历史 stamp 配 wall now 全过期：查 use_sim_time 与 /clock，不放宽阈值。","配置错位应被诊断，不该被阈值掩盖。")), ("latency 不等于 age。","未来时间单独失败。","等号规则由测试冻结。","Clock 不可信时默认 BLOCK。"), (("结果码","字符串/Enum","enum reason"),("阈值","frozen policy","record policy"),("差异","Python float 仍需 isfinite","Java double 同样有 NaN/Inf")), ("运行 stale、future、latency 三项测试并画出三条不同输入。","把 future 分支改成 accepted，预期 `test_future_sample_fails` 红；恢复并重跑。")),
    Unit("sequence 缺口与丢帧估计", "10、11、13 只说明缺了 12，不说明机器人为什么没收到", "`test_missing_sequence_reports_drop` 实测 missing=3 且 drop_ratio_exceeded。", "冻结序列语义内能计算窗口缺口和比例。", "不证明缺口发生在网络、驱动、录制还是生产者重启。", "简单层手算单缺口；中等层计算 total expected；困难层用 boot/run id 切断重启前后窗口。", (("Sequence", "生产者定义"),("Gap", "right-left-1"),("Expected", "received+missing"),("Reset", "新 session")), "把时间大间隔直接叫丢帧，或跨进程重启累计 sequence", "missing/drop=M；根因未知", "python", ("def missing_count(seq: list[int]) -> int:", "    return sum(", "        max(0, right - left - 1)", "        for left, right in zip(seq, seq[1:])", "    )"), (("函数只接收 sequence，避免混入 timestamp。","改成时间值会制造假丢帧结论。"),("sum 明确累计多个缺口。","只看最大 gap 会漏累计缺失。"),("严格用 gap-1 且负值归零。","少减 1 会把已收到的右端算丢；不 max 会产生负 missing。"),("保持原始相邻次序。","先 sort 会隐藏 reorder/duplicate。"),("闭合生成表达式。","语法边界错误会让检查器直接失败。")), (("10→13 缺 11、12，共 2。","先手算再信实现。"),("收到 3 条、缺 1 条，drop ratio=1/4。","分母是期望总数，不只是收到数。"),("9999→0 且 run_id 改变：结束旧窗口，新窗口从 0 开始；无 run_id 则原因未知。","sequence reset 必须有 session 证据。")), ("序列缺口只是观测，不是根因。","drop_ratio 分母为 received+missing。","duplicate/reorder 不应稀释丢帧率。","重启段用 run_id/boot_id 隔离。"), (("序列集合","`list[int]`","`long[]`/List<Long>"),("会话隔离","run_id 字段","boot/session record"),("差异","Python int 不溢出","Java long 需防 wraparound")), ("运行 missing 测试并人工解释为何最后 4→7 产生 missing=3。","把 `-1` 删除，预期 missing 断言红；恢复并 diff。")),
    Unit("重复、乱序与时钟回拨", "先分类再处理，绝不靠 sort 把事故现场整理成绿色", "duplicate 与 source-time reorder 两项参考测试真实通过。", "原始输入中的重复和 source 倒退会留下稳定 reason。", "不证明根因是 DDS、设备重启还是 ROS Time jump；共享模型没有 Clock jump callback。", "简单层分 duplicate/gap/reorder；中等层保留 arrival_index；困难层为同 stamp 和 Clock jump 建段而非伪造全序。", (("Duplicate", "同 sequence 再现"),("Reorder", "sequence 倒退"),("Time back", "source 不递增"),("Raw order", "必须保留")), "先 sort 再校验，或对负差取绝对值", "duplicate/reorder=M；clock jump=P", "python", ("def classify(previous: int, current: int) -> str:", "    if current == previous:", "        return \"duplicate\"", "    if current < previous:", "        return \"reorder_or_reset\"", "    return \"gap\" if current > previous + 1 else \"next\""), (("输入相邻序列，分类不修改它们。","让函数排序会破坏证据。"),("相等优先判重复。","若先判 `<` 不影响相等，但后续 gap 可能误分。"),("稳定 duplicate 原因单独计数。","并入 reorder 会失去处置差异。"),("倒退只能写 reorder_or_reset，避免越证据推根因。","直接写 reset 会伪造 boot 事实。"),("保守输出歧义分类。","接受倒退会污染窗口。"),("正向超过 1 为 gap，否则 next。","条件反转会把连续消息当丢帧。")), (("10、10、9 依次分类 next/duplicate/reorder_or_reset。","异常类别不能合并成 bad。"),("报告保存 arrival_index、source_stamp、sequence、classification。","保留原始顺序才能复盘。"),("相同 source stamp 只形成并列；Clock jump 建新 epoch，不能任意打破平局后称真实顺序。","确定性输出不等于真实全序。")), ("重复、乱序、缺口分开计数。","原始顺序与稳定排序视图并存。","回拨根因需要额外 Clock/session 证据。","同 timestamp 不保证唯一顺序。"), (("状态机","拥有 last value 的对象","封装状态 + Lock"),("去重集合","set","HashSet"),("差异","GIL 不保证协议原子性","线程安全集合也不决定业务顺序")), ("运行 duplicate 与 out-of-order 两项测试，核对 reason 不相同。","在 `analyze_stream` 前排序样本，预期乱序测试不再得到应有 reason 而红；恢复。")),
    Unit("确定性质量报告与安全 Gate", "报告不是一个健康分，而是一张逐条拒绝理由清单", "stream quality 的正常、空流、混合 Topic/Frame、policy 等用例均包含在 32/32 中。", "原因列表、accepted 与指标在固定样本上可重复。", "不证明这些阈值适合真实 AMR，也不证明报告会自动安全停车。", "简单层 reasons 空才接受；中等层合并多个原因并保持顺序；困难层拒绝让总分覆盖硬失败。", (("Metrics", "频率延迟年龄"),("Reasons", "稳定有序"),("Accepted", "reasons为空"),("Boundary", "不执行动作")), "用 health=0.83 覆盖 stale 或 TF 硬失败，或让质量工具发 cmd_vel", "Gate逻辑=M；权限规则=S/M", "python", ("unique_reasons = tuple(dict.fromkeys(reasons))", "return StreamReport(", "    sample_count=len(samples),", "    accepted=not unique_reasons,", "    reasons=unique_reasons,", ")"), (("按首次出现顺序去重，确保测试确定。","直接 set 会使输出顺序漂移。"),("构造不可变报告作为单一出口。","多处 return 容易漏字段。"),("保存输入数量，便于空流与窗口审计。","删除后无法解释频率样本规模。"),("唯一放行规则是没有原因。","改成分数阈值会绕过硬失败。"),("完整保存机器可读 reasons。","只留 message 会让上层脆弱解析。"),("闭合值对象，之后由上层显式消费。","在这里发动作会职责越界。")), (("正常 5 条：reasons=()、accepted=True。","绿灯也要携带样本规模与指标。"),("同一窗口同时 mixed_topics 与 mixed_frames，两个原因都保留。","只报首错会拉长排错回合。"),("频率过线但 stale：仍 BLOCK；降级权交给显式上层策略。","硬失败不能被平均值补偿。")), ("reasons 为空才 accepted。","原因去重但顺序稳定。","指标与硬门槛分开。","质量 Gate 不直接控制执行器。"), (("不可变报告","frozen dataclass","record + List.copyOf"),("有序去重","dict 保序","LinkedHashSet"),("差异","Python tuple 不保证元素内部不可变","Java record 也不自动深不可变")), ("运行 mixed 与 empty 测试，确认每个原因可解释。","把 `accepted=not unique_reasons` 改成 `True`，预期多个失败测试红；恢复。")),
    Unit("JSONL、rosbag2 与证据边界", "JSONL 是排练用账本，rosbag2 是 ROS 消息录像，两者不能改名互换", "Jazzy 与 `ros2 bag` CLI 本次真实可调用；JSONL 6 行、3 Topic 的加载测试真实通过。", "工具存在为 R，JSONL 解析/坏行失败为 M。", "没有 W05 sensor bag 的 record/info/play/consumer raw；不能声称 rosbag2 内容 R。", "简单层加载 JSONL；中等层按 source stamp 审计顺序；困难层设计白名单短 bag 的 record→info→play→consumer 闭环。", (("JSONL", "固定样本 M"),("record", "录 ROS 消息"),("info", "元数据可解析"),("play", "仍需消费者")), "把 JSONL 文件叫 bag，或只有 info 就宣称回放消费者正确", "CLI=R；JSONL=M；W05 bag=P", "bash", ("source /opt/ros/jazzy/setup.bash", "ros2 bag record -o evidence/w05_d05/sensor_sample /industrial/amr/scan", "ros2 bag info evidence/w05_d05/sensor_sample", "ros2 bag play evidence/w05_d05/sensor_sample --clock"), (("source 固定当前 Jazzy 环境。","省略可能调用不到插件或混入别的 distro。"),("白名单短录制，避免 `-a` 写满磁盘。","Topic 不存在会得到 0 消息；照抄命令不是 R。"),("读取 metadata、消息数、时长和类型。","info 成功不证明消费者语义。"),("发布 bag 并驱动 /clock。","无消费者输出仍不能证明质量 Gate 可回放。")), (("JSONL 6 行按原始顺序加载，坏 JSON 报 line 1。","Fallback 价值在确定性与错误定位。"),("record 后保存目录、metadata、hash 与 `info` raw。","证据必须能定位输入对象。"),("play --clock 后消费者用 sim time，比较 source-based 报告；当前只写计划 P。","完整证据链不能由 CLI 可用性替代。")), ("JSONL 永远不写成 rosbag2。","record/info/play 分别证明不同事实。","白名单和时长保护磁盘/隐私。","回放需 Clock、QoS 与消费者输出。"), (("离线回放","`json` + 文件 hash","Jackson/日志重放类比"),("ROS bag","同一 `ros2 bag` CLI","本文没有官方 Java ROS 路径"),("差异","JSONL 无 DDS/QoS/metadata","broker replay 也不等于 rosbag2")), ("运行 repository_jsonl、invalid_json、missing_field、empty_jsonl 四项测试。","删掉 JSON 错误的行号包装，预期 `test_invalid_json_has_line_number` 红；恢复。")),
    Unit("回放指纹、英语说明与 D06 交接", "同一输入和策略要得到同一报告，但不能把确定性夸成真实世界完整", "32/32 与 static 0 是 fresh；D05 英语视频本地播放、90 秒口述和英文日志均未执行。", "参考输入/策略下报告可复验，英语任务结构存在。", "不证明不同播放速率的 W05 bag、真实传感器来源或学习者口述。", "简单层 hash 输入；中等层记录 policy version 与指标 basis；困难层主动说 P，并把 per-stream reports 交给 D06。", (("Input hash", "固定数据"),("Policy ver", "固定规则"),("Source metrics", "应可重复"),("Arrival metrics", "受调度影响")), "只保存截图，或播放成功就写 fully verified", "fallback=M；英语与sensor replay=P", "python", ("fingerprint = {", "    \"input_sha256\": input_sha256,", "    \"policy_version\": \"w05-d05-v1\",", "    \"timestamp_basis\": \"source_ns\",", "    \"report_sha256\": report_sha256,", "}"), (("用结构化对象封闭指纹字段。","散落日志容易漏项。"),("输入 hash 防止同名文件被替换。","删除后两次报告可能根本不是同一输入。"),("策略版本参与可重复性条件。","规则变化后直接对比会得假差异。"),("声明 source basis，区分 wall arrival。","删掉会把播放调度抖动称传感器抖动。"),("报告 hash 检查输出是否一致。","只比 accepted 会漏指标/reasons 漂移。"),("闭合字典并用于证据归档。","加动态当前时间会破坏确定性。")), (("同一 JSONL 和策略跑两次，fingerprint 相同。","可重复要先固定输入和规则。"),("改变播放 rate 时，source-based 指标应不变，arrival-based 另栏。","数据内在指标与运行调度指标要分账。"),("90 秒英语按 Problem→Design→Evidence→Failure→Limit 说明 JSONL=M、W05 bag=P，并交付 D06。","能主动说限制才是工程表达。")), ("输入 hash 与策略版本必须同时固定。","source-based 与 arrival-based 指标分栏。","回放成功不等于数据正确。","D06 接收每流报告，不接收一个总分。","英语输出无录音/文本时保持 P。"), (("指纹","dict/frozen dataclass","record"),("哈希","`hashlib.sha256`","MessageDigest"),("差异","确定性报告仍依赖固定排序","Java 并发日志同样可能不确定")), ("对同一 JSONL 连跑两次并比较 report hash，写明 owner=reference。","把 policy version 改成当前时间，预期指纹一致性测试红；恢复固定版本。")),
)


# D06 data is appended below in a second patch to keep this patch reviewable.

