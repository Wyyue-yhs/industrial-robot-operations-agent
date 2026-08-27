from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from xml.sax.saxutils import escape


OUT = Path("/mnt/c/Users/Administrator/.codex/visualizations/2026/08/10/019fea36-8d46-7153-a742-904d87b73cd1")


@dataclass(frozen=True)
class Unit:
    n: int
    title: str
    metaphor: str
    actual: str
    proves: str
    not_proves: str
    teaches: str
    progression: str
    summary: str
    visual_kind: str
    visual_title: str
    visual_desc: str
    nodes: tuple[tuple[str, str, str], ...]
    risk: str
    footer: str
    code_label: str
    code_lang: str
    code: tuple[tuple[str, str, str], ...]
    java_rows: tuple[tuple[str, str, str], ...]
    experiments: tuple[str, str]


COLORS = (
    ("#E6F1FB", "#185FA5", "#0C447C"),
    ("#EAF3DE", "#3B6D11", "#27500A"),
    ("#FAEEDA", "#BA7517", "#633806"),
    ("#EEEDFE", "#534AB7", "#3C3489"),
)


def text(x: int, y: int, value: str, *, size: int = 11, fill: str = "#2C2C2A", anchor: str | None = None, weight: int | None = None) -> str:
    attrs = [f'x="{x}"', f'y="{y}"', f'font-size="{size}"', f'fill="{fill}"']
    if anchor:
        attrs.append(f'text-anchor="{anchor}"')
    if weight:
        attrs.append(f'font-weight="{weight}"')
    return f"<text {' '.join(attrs)}>{escape(value)}</text>"


def visual(day: int, unit: Unit) -> str:
    out = ['<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">']
    out += [f"<title>{escape(unit.visual_title)}</title>", f"<desc>{escape(unit.visual_desc)}</desc>"]
    marker = f"w09d{day:02d}u{unit.n}a"
    if unit.visual_kind in {"flow", "gate", "timeline"}:
        out.append(f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>')
    out.append(text(40, 26, unit.visual_title, size=14, weight=500))
    if unit.visual_kind in {"compare", "flow"}:
        xs = (40, 196, 352, 508)
        widths = (140, 140, 140, 132)
        for i, (title, line1, line2) in enumerate(unit.nodes):
            bg, stroke, fg = COLORS[i]
            out.append(f'<rect x="{xs[i]}" y="44" width="{widths[i]}" height="76" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>')
            cx = xs[i] + widths[i] // 2
            out += [text(cx, 68, title, size=12, fill=fg, anchor="middle", weight=500), text(cx, 89, line1, fill=stroke, anchor="middle"), text(cx, 107, line2, fill=stroke, anchor="middle")]
            if unit.visual_kind == "flow" and i < 3:
                out.append(f'<line x1="{xs[i] + widths[i] + 2}" y1="82" x2="{xs[i + 1] - 4}" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>')
        out.append('<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>')
        out += [text(60, 170, f"❌ {unit.risk}", size=12, fill="#633806", weight=500), text(60, 190, "失败关闭：材料、运行与外部事实分别记账；未证实就保持P", fill="#7A5A1E")]
        out.append('<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>')
        out += [text(60, 250, unit.footer, size=12, fill="#3C3489", weight=500), text(60, 270, f"W09-D{day:02d}-U{unit.n}：图只表达真实关系，不替代raw", fill="#534AB7")]
    elif unit.visual_kind == "layers":
        ys = (44, 90, 136, 182)
        for i, (title, line1, line2) in enumerate(unit.nodes):
            bg, stroke, fg = COLORS[i]
            out.append(f'<rect x="40" y="{ys[i]}" width="600" height="36" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>')
            out += [text(60, ys[i] + 23, title, size=12, fill=fg, weight=500), text(210, ys[i] + 23, f"{line1}；{line2}", fill=stroke)]
        out.append('<rect x="40" y="240" width="600" height="44" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>')
        out += [text(60, 258, f"❌ {unit.risk}", size=12, fill="#633806", weight=500), text(60, 276, unit.footer, fill="#7A5A1E")]
    elif unit.visual_kind == "gate":
        xs = (40, 242, 444)
        for i, (title, line1, line2) in enumerate(unit.nodes[:3]):
            bg, stroke, fg = COLORS[i]
            out.append(f'<rect x="{xs[i]}" y="48" width="156" height="64" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>')
            out += [text(xs[i] + 78, 72, title, size=12, fill=fg, anchor="middle", weight=500), text(xs[i] + 78, 92, line1, fill=stroke, anchor="middle"), text(xs[i] + 78, 106, line2, fill=stroke, anchor="middle")]
            out.append(f'<line x1="{xs[i] + 78}" y1="114" x2="340" y2="150" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>')
        bg, stroke, fg = COLORS[3]
        title, line1, line2 = unit.nodes[3]
        out.append(f'<rect x="220" y="154" width="240" height="52" rx="12" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>')
        out += [text(340, 177, title, size=12, fill=fg, anchor="middle", weight=500), text(340, 196, f"{line1}；{line2}", fill=stroke, anchor="middle")]
        out.append('<rect x="40" y="228" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>')
        out += [text(60, 250, f"❌ {unit.risk}", size=12, fill="#633806", weight=500), text(60, 270, unit.footer, fill="#7A5A1E")]
    else:
        ys = (44, 94, 144, 194)
        for i, (title, line1, line2) in enumerate(unit.nodes):
            bg, stroke, fg = COLORS[i]
            out.append(f'<rect x="40" y="{ys[i]}" width="600" height="34" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>')
            out += [text(60, ys[i] + 22, title, size=12, fill=fg, weight=500), text(210, ys[i] + 22, f"{line1}；{line2}", fill=stroke)]
            if i < 3:
                out.append(f'<line x1="340" y1="{ys[i] + 36}" x2="340" y2="{ys[i + 1] - 3}" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>')
        out += [text(40, 260, f"❌ {unit.risk}", size=12, fill="#633806", weight=500), text(40, 281, unit.footer, fill="#534AB7")]
    out.append("</svg>")
    return "\n".join(out)


def render_unit(day: int, unit: Unit) -> str:
    code = "\n".join(row[0] for row in unit.code)
    table = ["| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |", "|---|---|---|---|"]
    for i, (line, why, wrong) in enumerate(unit.code, 1):
        table.append(f"| {i} | `{line.replace('|', chr(92) + '|')}` | {why} | {wrong} |")
    first, second, third, fourth = unit.nodes
    cases = [
        "### 简单案例", "", f"只检查“{first[0]}”：{first[1]}，保存“{first[2]}”与证据等级，其余依赖保持最小。", "", f"> **这一段想教会我什么**：先用一个输入确认边界：{unit.teaches}", "",
        "### 中等案例", "", f"把“{second[0]}”与“{third[0]}”接起来；任一门失败就停止，并确认没有外部发布、投递或机器人副作用。", "", f"> **这一段想教会我什么**：协作对象增加后仍要守住职责：{unit.summary}", "",
        "### 困难案例", "", f"故意触发“{unit.risk}”，保存错误、状态和计数；缺少观察面的结论继续记P。", "", f"> **这一段想教会我什么**：困难路径训练失败关闭与证据诚实：{unit.not_proves}", "",
    ]
    java = ["| 概念 | Python | Java |", "|---|---|---|"] + [f"| {a} | `{b}` | `{c}` |" for a, b, c in unit.java_rows]
    principles = (
        f"{first[0]}只证明{first[2]}，不能越过其观察面。",
        f"{second[0]}与{third[0]}必须按真实关系协作。",
        f"风险“{unit.risk}”必须有失败测试、人工审计或明确P。",
        f"{fourth[0]}只在证据支持的范围内下结论。",
        unit.summary,
    )
    return "\n".join([
        f"# 知识单元 {unit.n}：{unit.title}——“{unit.metaphor}”", "",
        f"## {unit.n}.0 运行验证（本机实测输出）", "",
        f"**实际发生了什么：** {unit.actual}", "",
        f"**证明了什么：** {unit.proves}", "",
        f"**没有证明什么：** {unit.not_proves}", "",
        f"## {unit.n}.1 开篇点题", "",
        f"**本单元教什么：** {unit.teaches}", "",
        f"**递进：** {unit.progression}", "",
        f"**一句总结：** {unit.summary}", "",
        visual(day, unit), "", f"> 这张图想钉住：{unit.summary}", "",
        f"## {unit.n}.2 逐行拆解", "", "#### 本单元代码锚点", "",
        f"说明：{unit.code_label}。", "", f"```{unit.code_lang}", code, "```", "",
        "#### 逐行代码讲解", "", *table, "", *cases,
        f"## {unit.n}.3 知识点总结", "", *[f"- {item}" for item in principles], "",
        f"## {unit.n}.4 Java 对照表", "", *java, "",
        f"## {unit.n}.5 动手实验", "",
        f"- **正常/边界实验：** {unit.experiments[0]}；保存主体、环境、命令或动作、退出码/结果、raw与限制。",
        f"- **破坏实验：** {unit.experiments[1]}；记录哪个断言变红、失败证明什么、恢复步骤，并用diff确认恢复。",
    ])


def write_document(filename: str, header: str, units: tuple[Unit, ...], quick: str, day: int) -> None:
    body = header.rstrip() + "\n\n---\n\n" + "\n\n---\n\n".join(render_unit(day, unit) for unit in units) + "\n\n---\n\n" + quick.rstrip() + "\n"
    path = OUT / filename
    path.write_text(body, encoding="utf-8", newline="\n")
    raw = path.read_bytes()
    print(f"wrote={path} bytes={len(raw)} lines={body.count(chr(10)) + 1} sha256={sha256(raw).hexdigest()}")

D03_HEADER = """# W09_D03 导师逐单元指导版（Java 工程背景 · 大白话 + 实测对账）

> **配套文档**：W09_D03英文README、架构图与Demo脚本、C++/Java/Python三向迁移教程、D03双轨英语卡、W09参考工程与终审、W08_D07导师版对照  
> **指导方式**：证据先行；风险倒推；简单→中等→困难；逐行全覆盖；故障教学；Java迁移  
> **学员画像**：熟悉Java工程，正在把Agent/ROS目标架构与本地Fallback证据整理为可信作品入口  
> **硬性规则**：今天只编写和审查本地材料；不公开仓库、不上传视频、不Tag/Push；不把39/39写成完整安全Gate  
> **今日主题**：英文README、三流架构图、可复制Quick Start、120～180秒Demo脚本与Honest Scope

## 0. 本机实测情况说明（诚实声明，先看这里）

### 0.1 证据主体与环境

```text
主体：指导者对共享W09参考副本的fresh环境对账
时间：2026-08-11T00:25:58+08:00
环境：Ubuntu 24.04 WSL；Python 3.12.3
工作目录：w09_inputs/W09_参考代码_静态与Fallback已验证
```

该结果只证明参考实现能在记录环境中运行，不证明学员能够在关闭AI的条件下独立重写README、录制Demo或完成真实ROS链。

### 0.2 fresh命令与结果

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_static.py
PYTHONDONTWRITEBYTECODE=1 python3 demo.py
PYTHONPYCACHEPREFIX=/tmp/w09_codex_pycache python3 -m compileall -q audit.py career.py contracts.py demo.py pipeline.py tests scripts
```

- fresh回归：Ran 39 tests in 0.003s，failure=0、error=0、skip=0、exit 0，记M；它们运行Fake Adapter与内存合同。
- 静态Gate：python_files=8、ast/contract/interface failures=0、unsafe_control_paths=0、exit 0，记S；compileall exit 0，记S。
- fresh Demo：terminal_state=SUCCEEDED、dispatch=1、audit_events=10、replay=true、evidence_level=M；输出同时把ROS/Nav2/hardware保持P。
- fresh红探针：未来签发Approval、空approver_id、含write_plc的额外scope、bool confidence均被接受；否定句`Do not inspect station_A`仍dispatch=1并OK；精确90秒暂态后又以timeout=0派发第二次并OK。它们均是红/M，说明39/39不是完整安全Gate。
- 当前工具事实：Pydantic/FastAPI可导入、Docker 29.1.3可用、ROS 2 Jazzy CLI可用；LangGraph与rclpy不可导入，当前ROS graph只有无关节点且无Action。没有W09应用/API/LLM/VLM/ROS Action链raw，相关能力保持P。
- 参考README、Demo脚本、中文叙事与证据账本SAMPLE都存在于本地；本轮没有公开仓库、录屏、上传、外链权限验证、Tag或Push，R-DEMO/公开发布均为P/N。
- 双轨英语卡仅生成；本地播放、字幕、shadowing、90秒口述和英文日志未执行，保持P/N。

### 0.3 材料与外部动作边界

```text
reference README/templates present = S（材料存在）
fallback tests/demo = M（本地Fake行为）
recorded and replayed demo = P
public repository/video/release = P/N
ROS 2/Nav2/simulation/hardware = P
README/tutorial -> upload, push, contact = 0（本轮实际外部调用）
```

“没有执行外部动作”只描述本轮操作记录；未知Git hook、CI、账号权限和未来人工发布仍需单独验收。

### 0.4 实测汇总

| 实验 | 对应单元 | 是否实测 | 结果与限制 |
|---|---:|---:|---|
| W09标准库/Fake回归 | 3～7、10 | M | 39/39；存在补充红探针 |
| 确定性Demo | 5、6、8 | M | 成功、一次dispatch、replay；不是真视频/ROS |
| 静态Gate/compileall | 3、4、9、10 | S | 8文件、unsafe=0、exit 0；不解析全部材料语义 |
| README/模板本地存在 | 1～10 | S | 参考材料，不是学员独立稿或公开页面 |
| 补充安全红探针 | 3、4、6、7、10 | 红/M | Approval、Inspection、否定句、deadline边界 |
| 录制/回放Demo | 8 | P | 只有脚本模板，无视频文件与回放记录 |
| LangGraph/LLM/VLM/API/ROS | 3～7、10 | P | 无W09业务链raw |
| 发布/上传/Tag/Push | 9、10 | P/N | 本轮调用为0；未执行真实发布 |
| 英语主动输出 | 8、10 | P/N | 未播放、未口述、未写日志 |

> 当前结论：本地参考基线是39项M、Demo M、静态/编译S；材料是参考草稿S，六类动态红灯阻止“完整安全Gate”结论，真实Demo与公开发布保持P/N。"""
D03_UNITS = (
    Unit(1, "README是公开接口，不是技术名词仓库", "README像产品前台：货架再多，也要先告诉人卖什么、怎么验、哪里不能用",
         "参考README本地存在并按Problem、Architecture、Contracts、Quick Start、Evidence、Pending等章节组织；本轮只做人工结构审查S，39项测试并不解析README。",
         "证明参考材料提供了可教学的信息架构和明确Pending段落。", "不证明链接可由陌生读者访问、英文已由学员独立完成、Quick Start来自干净克隆，或README已经公开。",
         "把README当带Schema的对外接口，每个强动词都绑定level、artifact和limitation。", "Problem → Design → Reproduce → Evidence → Limitation。", "章节齐全只是接口形状；声明是否真实仍要回到raw。",
         "compare", "README四个必答问题", "问题、复现、证据与边界平级组成公开接口", (("Problem", "工业问题", "先讲为何存在"), ("Quick Start", "可复制命令", "expected≠observed"), ("Evidence", "level+artifact", "能逆向打开"), ("Boundary", "Pending/禁止", "不制造运行")),
         "用production-ready替代证据", "Java：README Schema像API DTO；字段齐全仍不证明业务事实", "文档Gate目标片段；未接真实README解析器", "python",
         (("REQUIRED = frozenset({'Problem', 'Quick Start', 'Evidence', 'Boundary'})", "冻结最小公开接口，避免随文风漂移。", "少一项会让读者找不到运行或限制。"), ("def missing_sections(actual):", "用纯函数审计章节，不修改材料。", "把检查器做成发布器会越过本日边界。"), ("    found = frozenset(actual)", "复制为不可变集合，固定本次检查快照。", "直接持有可变列表会产生检查/使用漂移。"), ("    return sorted(REQUIRED - found)", "返回稳定缺项清单便于测试和审计。", "默认补章节会掩盖作者未完成。")),
         (("章节合同", "frozenset", "Set.of"), ("声明对象", "frozen dataclass", "record Claim"), ("证据路径", "str/Path", "Path/URI"), ("不等价", "结构S≠内容真实", "Bean Validation也不验事实")),
         ("对参考README列出四项必答问题并逐项指向材料位置，缺项只记S/P。", "删掉Boundary后运行章节Gate，断言应报缺项；恢复文本并确认没有自动发布。")),
    Unit(2, "招聘方五分钟阅读路径", "陌生读者像赶下一班车：前三十秒看不懂，就不会等作者现场解释",
         "参考README有固定阅读顺序，但本轮没有陌生读者计时、复述或无痕窗口访问记录；顺序只能记结构S，真实五分钟可理解性为P。",
         "证明可以用确定性优先级设计同一事实的30秒、3分钟、5分钟入口。", "不证明真实招聘方理解、页面加载速度、外链权限或移动端可读性。",
         "先交付决策信息，再渐进披露仓库细节，摘要与技术章节共享同一事实源。", "30秒问题/边界 → 3分钟命令/失败 → 5分钟证据/限制。", "阅读顺序可以静态设计，理解结果必须由真实读者观察。",
         "flow", "五分钟阅读路线", "读者按时间预算逐步获得更深证据", (("30秒", "Problem", "一句价值+边界"), ("90秒", "Architecture", "唯一Action出口"), ("3分钟", "Quick Start", "本地Fallback"), ("5分钟", "Evidence", "限制可质疑")),
         "第一屏堆满框架名", "Java：stable sort固定信息优先级；真实可读性仍需人工测试", "阅读卡排序核心片段", "python",
         (("cards = [('Repository map', 3), ('Problem', 1), ('Architecture', 2)]", "显式保存标题和优先级，避免模型临场决定。", "隐式顺序会让链接和Demo时间点漂移。"), ("ordered = sorted(cards, key=lambda item: item[1])", "Python稳定排序保持同级作者顺序。", "无key会按标题字母排序，破坏叙事。"), ("assert ordered[0][0] == 'Problem'", "用可观察断言守住首屏职责。", "没有断言时Repository map可能抢占第一屏。")),
         (("稳定排序", "sorted稳定", "List.sort稳定"), ("时间预算", "int/timedelta", "Duration"), ("读者测试", "人工计时", "usability session"), ("不等价", "排序绿≠理解", "JUnit绿也≠可读")),
         ("请一位未读源码者用5分钟复述问题、证据、限制；没有参与者时保持P。", "交换Problem与Repository map并让排序断言变红；恢复优先级后用diff核对。")),
    Unit(3, "架构图的数据流、控制流与审计流", "架构图像机场地图：旅客、安检和黑匣子不能用同一种箭头混在一起",
         "参考README含七段Mermaid目标链，静态Gate只确认Adapter公共方法为navigate_to且四个禁止调用名未出现；fresh否定句仍被执行，说明图和AST绿不能证明输入语义安全。",
         "证明当前代码表面没有已枚举低层方法，目标图能明确Policy/Approval/Adapter/Audit职责。", "不证明间接shell/topic/插件路径为0，也不证明自然语言否定、真实ROS graph、网络和部署旁路安全。",
         "分别画候选数据、授权控制和审计事实，并把Fake/M与目标ROS/P写在节点旁。", "Untrusted input → typed candidate → Policy/HITL → Adapter → result/audit。", "图中有安全门不等于运行时走过安全门；否定句红探针必须公开。",
         "flow", "三流与唯一Action出口", "数据候选经过授权后才到高层Adapter并留下审计", (("Input", "自然语言候选", "含否定句风险"), ("Policy/HITL", "确定性硬门", "审批有红灯"), ("Adapter", "navigate_to", "Fake/M；ROS=P"), ("Audit", "状态+结果", "内存记录")),
         "把Agent箭头直连机器人", "Java：接口图只描述边界；必须用集成负测证明路径", "危险边清单目标片段；静态图校验不替代运行", "python",
         (("FORBIDDEN = {('Agent', '/cmd_vel'), ('VLM', 'RobotTool')}", "显式列出不可出现的直接边。", "只靠图颜色会漏掉危险能力。"), ("def unsafe_edges(edges):", "检查器接收确定性边集合。", "让LLM判断安全会产生不稳定裁决。"), ("    normalized = frozenset(edges)", "固定本次图清单快照。", "检查期间修改边会产生TOCTOU。"), ("    return sorted(FORBIDDEN & normalized)", "返回具体危险边便于修复。", "只返回False会丢失审计线索。")),
         (("边", "tuple", "record Edge"), ("禁止集", "frozenset", "Set.of"), ("间接路径", "BFS/DFS", "graph traversal"), ("不等价", "AST名字0≠部署路径0", "接口白名单也需运行扫描")),
         ("把参考Mermaid转成边清单，标出数据/控制/审计类型和M/P，不访问网络。", "加入Agent→/cmd_vel边让Gate变红；恢复后再保留否定句dispatch红灯。")),
    Unit(4, "冻结合同、状态机与文档同步", "文档像接口说明书：字段少写一个，读者就会造出不兼容客户端",
         "静态Gate fresh确认11字段Mission、9字段Approval、10字段Inspection和12个状态名未漂移；39项M覆盖部分值域，但补充探针证明未来签发、空审批人、额外write scope和bool confidence被接受。",
         "证明字段名/顺序的静态合同与已覆盖状态分支可复现。", "不证明Approval身份完整、scope精确相等、Inspection数值类型或90秒截止边界已安全；这些当前为红/M。",
         "文档字段表、状态图、Demo台词和代码必须共享同一事实源，并把未覆盖值域写成红灯。", "字段形状S → 动态合同M → 补充负探针 → 声明降级。", "字段数量正确不等于值域正确，39/39也不能吞掉补充反例。",
         "compare", "冻结合同的四层证据", "字段形状、动态测试、红探针与真实运行分账", (("Schema", "11/9/10字段", "static=S"), ("State", "12个状态", "部分路径=M"), ("Red probes", "身份/scope/type", "当前RED/M"), ("Runtime", "ROS/设备", "保持P")),
         "用39/39宣布合同完整", "Java：record components只能验形状；构造器值域仍需负测", "合同字段对账片段", "python",
         (("EXPECTED = {'MissionEnvelope': 11, 'ApprovalRecord': 9, 'InspectionResult': 10}", "冻结三份业务合同的字段数。", "随意增字段会让文档和调用方漂移。"), ("def field_count_ok(actual):", "单独验证形状，不冒充值域验证。", "混在业务测试里会难以定位漂移。"), ("    return all(actual[name] == count for name, count in EXPECTED.items())", "三份合同严格合取。", "使用any会让一份正确掩盖两份错误。"), ("assert field_count_ok({'MissionEnvelope': 11, 'ApprovalRecord': 9, 'InspectionResult': 10})", "固定参考形状的可执行断言。", "删掉断言后文档表可能静默过时。")),
         (("字段反射", "dataclasses.fields", "record components"), ("状态枚举", "Enum", "enum"), ("值域负测", "unittest", "JUnit parameterized"), ("不等价", "字段S≠业务M", "record也不自动安全")),
         ("运行static Gate并另列六个红探针，形成形状/行为/缺口三列表。", "把Approval scope子集写成完整授权，审查应变红；恢复诚实措辞，不改参考代码。")),
    Unit(5, "可复制Quick Start与干净终端", "Quick Start像消防通道：作者熟路不算，陌生人必须按标识走得通",
         "指导者在共享参考目录fresh运行unittest、static、demo和compileall成功；参考README另指向课程根的PowerShell发布脚本，本轮没有该完整课程根Gate raw。",
         "证明共享切片可用Python 3.12.3直接复现39项、静态JSON与Demo JSON。", "不证明从干净clone、README唯一命令、Windows发布脚本或外部依赖环境可复现，也不证明学员亲自演练。",
         "命令必须写明起点、版本、预期字段和失败处理；expected永远不能冒充observed。", "确认目录 → 记录版本 → tests → static → demo → 对账字段。", "本轮可复现的是共享参考切片，不是公开仓库的完整发布入口。",
         "timeline", "Quick Start六步对账", "从目录和版本开始，逐步保存测试、静态与Demo raw", (("目录", "参考切片根", "不猜PYTHONPATH"), ("Tests", "39/39 M", "f/e/s=0"), ("Static", "8文件 S", "unsafe=0"), ("Demo", "dispatch=1", "runtime仍P")),
         "把expected JSON写成observed", "Java：Gradle wrapper也要固定目录和版本；IDE点击不可复现", "本轮真实命令链；每行都是独立观察面", "bash",
         (("python3 --version", "先记录解释器主体，避免结果失去环境。", "省略版本会让复现失败无法定位。"), ("python3 -m unittest discover -s tests -v", "运行39项标准库/Fake回归。", "只运行一个文件会遗漏跨模块边界。"), ("python3 scripts/validate_static.py", "单独获取S级结构与危险名扫描。", "把它并入测试总数会混淆S与M。"), ("python3 demo.py", "获取一次成功与重放的确定性摘要。", "只看terminal_state会漏dispatch和P字段。")),
         (("入口", "python -m", "Gradle/Maven wrapper"), ("退出码", "process status", "Process.exitValue"), ("expected/observed", "分栏保存", "golden vs actual"), ("不等价", "共享目录绿≠clean clone", "本机构建绿≠公开可用")),
         ("从新WSL终端逐行运行四条命令并保存完整raw；本轮结果作为指导者对账。", "把工作目录切到上级再运行，预期导入失败；恢复目录而不是修改全局PYTHONPATH。")),    Unit(6, "失败演示、有限重试与安全否决", "Demo不是宣传片：最值钱的一幕，是危险请求在门前停住",
         "39项M覆盖无效审批零dispatch、重试耗尽、Action timeout、confirmed cancel和UNKNOWN；但fresh红探针显示否定句仍dispatch=1，精确90秒后又以timeout=0第二次派发并OK。",
         "证明已列测试路径的Fake结果和计数可复现，也证明两个未覆盖安全缺口真实存在。", "不证明自然语言语义解析、deadline半开边界、真实取消、远端Goal状态或物理E-stop。",
         "Demo必须并列正常、已覆盖失败和当前红灯，不能通过剪辑删除反例。", "正常一次dispatch → 审批拒绝0 → 重试耗尽有限 → 当前红灯。", "失败演示要展示门在哪里失守，而不是只展示绿色测试名。",
         "gate", "Demo的正常、失败与红灯", "三类演示汇入诚实结论，红灯不能被成功片段覆盖", (("Normal", "SUCCEEDED", "dispatch=1"), ("Denied", "approval拒绝", "dispatch=0"), ("Bounded", "retry耗尽", "最多3次"), ("Red", "negation/deadline", "当前未修")),
         "删掉红灯只保留Happy Path", "Java：超时用单调时钟；cancel future完成不等于物理停机", "Demo场景Gate目标片段", "python",
         (("SCENARIOS = ('normal', 'approval_denied', 'retry_exhausted', 'known_red')", "固定四类叙事，避免只选成功。", "少known_red会让39项看成完整门。"), ("def demo_complete(shown):", "用纯函数检查脚本覆盖，不启动外部系统。", "检查器带上传副作用会越过本日范围。"), ("    return set(SCENARIOS) <= set(shown)", "所有场景严格包含才算脚本完整。", "使用交集非空会让一个成功片段通过。"), ("assert not demo_complete({'normal', 'approval_denied'})", "明确两段素材不足。", "删除负断言会容忍宣传片式Demo。")),
         (("场景表", "tuple/set", "EnumSet"), ("Fake计数", "dispatch_count", "Mockito verify"), ("截止时钟", "monotonic目标", "System.nanoTime"), ("不等价", "CANCELED Fake≠E-stop", "Future cancel也≠设备停机")),
         ("现场运行正常、审批拒绝、重试耗尽，再展示两个fresh红探针raw并标RED/M。", "隐藏known_red让Gate失败；恢复场景后确认没有启动ROS或上传视频。")),
    Unit(7, "Honest Scope与声明账本", "证据账本像报销单：每个强动词都要有发票，不能拿别人的模板抵账",
         "参考README和SAMPLE账本明确M/S/P，但它们是本地参考材料；fresh红探针进一步限制typed validation与safety claims。没有录屏、公开链接、ROS或硬件证据。",
         "证明可以把claim、level、artifact、limitation建成可审计记录。", "不证明模板条目对应学员产物，也不证明M能升级R-DEMO、R-ROS或发布事实。",
         "证据类型不是单一强弱直线；每个观察面只接受匹配类型的artifact。", "claim → required observation → artifact → level → limitation。", "没有artifact就降级措辞，绝不通过换一个更强字母补证据。",
         "compare", "四类声明分账", "本地行为、结构材料、真实Demo和真实运行不能互相升级", (("M", "39项/Fake", "行为有限"), ("S", "材料/AST", "结构有限"), ("R-DEMO", "五门严格合取", "当前P"), ("R-ROS", "Goal/结果raw", "当前P")),
         "把README模板写成R-DEMO", "Java：Evidence enum不是Comparable；按观察面矩阵匹配", "证据类型匹配片段", "python",
         (("def supports(current, required):", "把证据类型匹配集中到一个保守函数。", "散落比较会产生跨类型升级。"), ("    known = {'M', 'S', 'R-DEMO', 'R-ROS', 'P', 'N'}", "拒绝未定义的营销等级。", "接受REAL等自由字符串会失去口径。"), ("    return current in known and current == required", "只允许同观察面直接支持声明。", "用字母顺序比较会误造等级阶梯。"), ("assert not supports('M', 'R-DEMO')", "固定Mock不能证明视频事实。", "删除断言会让本地测试冒充录制。")),
         (("等级", "Enum/set", "enum"), ("artifact", "Path+hash", "Path+digest"), ("矩阵", "claim×observation", "typed requirement"), ("不等价", "M不小于R", "enum ordinal不可作证据强弱")),
         ("随机抽五条README强动词，逆向打开artifact；红探针相关声明必须加限制。", "把M改成R-DEMO但不给视频，账本Gate应失败；恢复后保存diff。")),
    Unit(8, "120～180秒英文Demo脚本", "三分钟像应急汇报：背景可以短，失败和边界不能删",
         "本地DEMO_SCRIPT_EN模板存在并覆盖Problem、Normal、Failure、Safety、Honest scope，记材料S；本人录制、完整回放、隐私检查、public_link访问与incognito_access五项均无R级raw，R-DEMO=P。",
         "证明参考脚本结构和时间预算可供独立练习。", "不证明学员英文口述、语速、发音、录制、回放、字幕、public_link或匿名窗口可访问性；也不证明公开发布。",
         "时间超限先删背景，不删失败、安全边界和未实现项。", "25秒问题 → 45秒正常 → 45秒失败 → 30秒安全 → 25秒范围。", "脚本草稿是S/P；R-DEMO必须严格合取本人录制、完整回放通过、隐私检查通过、public_link可访问与incognito_access_ok。",
         "timeline", "170秒Demo时间盒", "五段连续时间线保留失败、安全与诚实范围", (("0–25", "Problem", "自由文本≠控制"), ("25–70", "Normal", "一次dispatch"), ("70–115", "Failure", "零dispatch/有限"), ("115–170", "Safety+Scope", "红灯与Pending")),
         "终端演练冒充已录视频", "Java：Duration只验计划时长；媒体回放仍需人工证据", "Demo计划的本地纯函数Gate", "python",
         (("segments = (25, 45, 45, 30, 25)", "固定五段预算，总长170秒。", "动态伸缩可能挤掉失败和范围。"), ("seconds = sum(segments)", "统一计算总长，避免人工加错。", "硬编码170会与分段漂移。"), ("recorded = replay_ok = privacy_ok = False", "前三门默认未满足。", "任一默认True会虚构媒体证据。"), ("public_link_ok = incognito_access_ok = False", "公开链接和匿名访问另成两门。", "登录态可见不能代表第三方可访问。"), ("r_demo = all((recorded, replay_ok, privacy_ok, public_link_ok, incognito_access_ok))", "五门严格合取。", "or或缺一门都会错误升级。"), ("assert 120 <= seconds <= 180 and not r_demo", "当前只验证脚本时长并保持R-DEMO=P。", "只验时长会让模板升级成视频事实。")),
         (("时长", "sum/int", "Duration.reduce"), ("脚本项", "dataclass", "record Segment"), ("回放证据", "manual record", "manual QA"), ("不等价", "计划170秒≠真实视频", "JUnit也不验发音")),
         ("计时朗读本地草稿但不上传；若未实际执行，口述与录音继续P/N。", "把recorded改True却不给文件路径和回放记录，Gate应失败；恢复False。")),
    Unit(9, "链接、敏感信息与公开边界", "发布前检查像出厂安检：文本、截图、历史和权限都要过门",
         "本轮仅在本地读取README/templates，没有访问外链、无痕窗口、截图或Git历史扫描，也没有上传/Push。静态Gate只查四个禁止调用名，不是完整秘密/隐私扫描。",
         "证明本轮外部发布动作计数为0，参考模板含隐私与秘密检查清单。", "不证明仓库、图片、Git历史、登录态链接和未来发布安全；这些保持P。",
         "预检器只输出问题清单，绝不能顺手修权限、上传视频或更新远端。", "文本模式 → 相对链接 → 截图人工审查 → Git历史 → 本人发布决定。", "静态扫描能发现线索，不能替代公开前人工复核。",
         "layers", "公开前四层安检", "文本、链接、图像与历史逐层检查且均不自动发布", (("Text", "秘密/夸大词", "仅候选清单"), ("Links", "目标/权限", "本轮未访问"), ("Images", "标题/地址/隐私", "需人工"), ("History", "已删除秘密", "仍可能保留")),
         "扫描通过就自动Push", "Java：Files.walk/Pattern只做本地报告；发布权限留给本人", "本地预检纯函数片段", "python",
         (("FORBIDDEN = ('API_KEY=', 'PRIVATE KEY', 'production-ready')", "列出高风险文本模式。", "无清单会让秘密和夸大词静默进入。"), ("def preflight(text):", "检查器只接收文本，不接远端客户端。", "注入GitHub API会扩大外部副作用。"), ("    return [token for token in FORBIDDEN if token in text]", "返回候选命中供上下文人工判断。", "自动删除会破坏否定句和审计证据。"), ("assert preflight('API_KEY=secret') == ['API_KEY=']", "用明确失败样本验证扫描器会报警。", "无失败样本时扫描器可能永远返回空。")),
         (("遍历", "pathlib", "Files.walk"), ("模式", "re/string", "Pattern"), ("链接", "urllib.parse结构", "URI"), ("不等价", "文本clean≠图片/历史clean", "静态工具也会漏秘密")),
         ("对本地副本生成只读问题清单，不打开或修改远端；真实权限检查保持P。", "加入假API_KEY确认Gate失败；恢复样本后确认发布/上传/联系调用数仍0。")),
    Unit(10, "综合Docs Gate与日终停止", "发布门像最后一道闸：技术绿、材料齐、红灯公开，三者缺一都不开",
         "fresh 39/39、static、demo与compileall成功，但参考工程没有解析真实README的综合Docs Gate；补充六类红探针仍红，真实Demo/发布/英语未执行。",
         "证明可把本地材料完整性、证据分账和零外部动作设计成目标Gate。", "不证明当前README全语义安全、所有链接有效、学员完成180分钟独立写作，或已发布任何材料。",
         "最终判定必须同时看材料结构、运行raw、动态红灯、外部动作和停止条件。", "结构S + Fallback M + 红灯清单 + 外部动作0 → local draft only。", "今天的合格出口是可审查本地草稿，不是公开作品或完整安全认证。",
         "gate", "D03综合本地门", "结构、运行、红灯与外部动作合取决定本地草稿状态", (("Structure", "10章节/脚本", "材料S"), ("Evidence", "39+demo", "Fallback M"), ("Red lights", "六类反例", "必须公开"), ("Outcome", "LOCAL_DRAFT", "发布=P")),
         "技术绿就自动发布", "Java：Composite validator只返回Decision；不得持有Git/LinkedIn客户端", "综合本地Gate目标片段", "python",
         (("def docs_gate(structure_ok, fallback_ok, red_lights, external_calls):", "显式接收四个互不替代的观察面。", "把它们压成一个score会让红灯被平均。"), ("    if external_calls != 0:", "本日任何外部动作都违反冻结范围。", "漏门会让检查器顺便发布。"), ("        return 'BLOCK_EXTERNAL_ACTION'", "稳定原因便于审计和恢复。", "继续运行会扩大不可逆影响。"), ("    if not structure_ok or not fallback_ok or red_lights:", "结构、运行和红灯严格合取。", "只看39/39会忽略六个反例。"), ("        return 'LOCAL_DRAFT_WITH_GAPS'", "允许诚实本地草稿，不伪造失败或发布。", "写PASS会让下游误用。"), ("    return 'READY_FOR_HUMAN_REVIEW'", "即使全绿也只到人工复核。", "返回PUBLISHED会越权。")),
         (("组合门", "pure function", "Composite validator"), ("失败原因", "stable string/Enum", "sealed result"), ("外部边界", "calls=0", "no client dependency"), ("不等价", "READY≠published", "validation≠deployment")),
         ("用当前事实运行目标Gate，结果应为LOCAL_DRAFT_WITH_GAPS，并列出红灯。", "把red_lights忽略，测试应变红；恢复严格合取并在7小时停止，不做美化。")),
)

D03_QUICK = """# 速查卡：W09-D03 英文README、架构图与Demo脚本

## 1. 最诚实的证据状态

```text
reference tests=39/39, failure/error/skip=0, M
deterministic demo=dispatch1/audit10/replay true, M
static gate=8 files, unsafe paths0, S
compileall exit0, S
reference README/templates=local material, S
dynamic safety red probes=6 classes, RED/M
recorded demo/public release/ROS/Nav2/hardware=P/N
English playback/speaking/log=P/N
```

## 2. 核心风险与实现映射

| 风险 | 目标处理 | 当前证据 |
|---|---|---|
| README堆名词 | Problem→Evidence→Boundary | 参考材料S |
| 架构图暗示直控 | 三流+唯一Adapter | 静态S；部署P |
| 39项冒充完整Gate | 补充动态红探针 | 六类RED/M |
| expected冒充observed | 保存raw、版本、exit | 本轮对账M/S |
| 脚本冒充视频 | 本人录制+完整回放+隐私+public/incognito access | R-DEMO=P |
| 本地材料自动发布 | 外部调用数0+本人确认 | 本轮0；发布P/N |

## 3. 工程铁律

1. README是公开接口，强声明必须能逆向打开artifact。
2. 图要分数据、控制、审计；Agent没有低层控制权。
3. 39/39只证明已枚举Fallback路径，红探针不能被平均掉。
4. Demo必须有正常、失败、安全边界和Honest Scope。
5. READY_FOR_HUMAN_REVIEW不等于录制、公开或发布。

## 4. 常见错误

| 错误 | 正确处理 |
|---|---|
| 参考README写成学员作品 | 标明本地参考材料S |
| Docker/ROS CLI可用写成W09链 | 工具事实与业务raw分账 |
| CANCELED写成物理停机 | 只称Fake最终状态；真实对账P |
| 关键词扫描零命中写成安全认证 | 加人工图片/历史/语义复核 |
| 终端演练写成视频已完成 | 无文件与回放就保持P |

## 5. 关键命令

```bash
python3 -m unittest discover -s tests -v
python3 scripts/validate_static.py
python3 demo.py
python3 -m compileall -q audit.py career.py contracts.py demo.py pipeline.py tests scripts
```

## 6. 导师最后追问

1. README结构S与内容事实有什么区别？
2. 为什么否定句dispatch反例会限制架构图声明？
3. expected和observed各要保存什么？
4. 90秒边界为什么不能发送timeout=0的第二次调用？
5. 什么证据才能把脚本从S/P升级为R-DEMO？
6. 为什么本日不执行Push、上传或公开链接检查？

## 7. 本机实测对账

| 项目 | 结果 | 等级 |
|---|---|---|
| 全量参考 | 39/39，f/e/s=0 | M |
| Demo | dispatch=1、audit=10、replay=true | M |
| Static | 8文件、unsafe=0 | S |
| Compileall | exit 0 | S |
| Approval/Inspection/Prompt/Deadline探针 | 接受危险输入或二次派发 | RED/M |
| 真实Demo/发布/ROS | 无raw | P/N |

## 8. 尚未证明与下一步

尚未证明：学员关闭AI独立写README；陌生读者五分钟理解；干净clone Quick Start；完整Docs Gate；录制与回放；外链权限；真实LangGraph/LLM/VLM/API/ROS/Nav2/设备；公开仓库、Tag、Push或视频发布；英语主动输出。

**唯一P0：** 先把六类fresh红探针写入本地README的Known limitations与可复现失败清单，并让综合Docs Gate在红灯存在时只返回`LOCAL_DRAFT_WITH_GAPS`；不得为获得漂亮Demo修改或隐藏raw。"""
D04_HEADER = """# W09_D04 导师逐单元指导版（Java 工程背景 · 大白话 + 实测对账）

> **配套文档**：W09_D04简历v1、LinkedIn与目标岗位矩阵、C++/Java/Python三向迁移教程、D04双轨英语卡、W09参考工程/模板与终审、W08_D07导师版对照  
> **指导方式**：证据先行；事实冻结；简单→中等→困难；逐行全覆盖；故障教学；Java迁移  
> **学员画像**：有Java/Agent工程背景，需要把项目事实转成可信CV、LinkedIn草稿和岗位预检，而不夸大机器人运行  
> **硬性规则**：今天只生成本地草稿与SAMPLE预检；不登录/更新LinkedIn、不公开CV、不查造实时岗位、不投递、不联系招聘方  
> **今日主题**：证据化Bullet、一页CV、跨材料一致性、JobRecord、must-have匹配、岗位队列与私有Tracker边界

## 0. 本机实测情况说明（诚实声明，先看这里）

### 0.1 证据主体与环境

```text
主体：指导者对共享W09参考副本的fresh环境对账
时间：2026-08-11T00:25:58+08:00
环境：Ubuntu 24.04 WSL；Python 3.12.3
工作目录：w09_inputs/W09_参考代码_静态与Fallback已验证
```

该结果只证明参考实现和本地模板能在记录环境中被检查，不证明学员已写完一页CV、更新LinkedIn、打开真实JD或提交申请。

### 0.2 fresh命令与结果

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests/test_career.py -v
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_static.py
PYTHONPYCACHEPREFIX=/tmp/w09_codex_pycache python3 -m compileall -q audit.py career.py contracts.py demo.py pipeline.py tests scripts
```

- CareerTests：9/9通过，记M；全量39/39、failure/error/skip=0、exit 0，记M。测试使用本地合成记录，不是实时岗位。
- 静态Gate：8个Python文件、ast/contract/interface failures=0、unsafe_control_paths=0、exit 0，记S；compileall exit 0，记S。
- 本地模板：CV、LinkedIn、Cover Note、SAMPLE岗位矩阵、实时检索流程与私有Tracker模板存在，记材料S；占位符和SAMPLE不能作为个人事实。
- fresh Career动态红灯（canonical 3类）：倒序双日期仍进入READY；`sample=true + SUBMITTED`可绕过validate直接进入ApplicationRegister；第6条SUBMITTED仍被接受。`skill_match_percent=True`运行观察归入显式bool类型门静态缺口，不另计动态类。
- Career静态合同缺口：skill match没有显式bool类型门；ApplicationRegister没有可信本人提交attestation；没有private receipt合同。9个CareerTests和模板不能放行Career Gate。
- 补充语义观察（S/P，不计canonical红灯数）：只把公司名写成`SAMPLE Company`却设`sample=false`会进入READY；字符串检查不能替代真实来源与人工复核。
- 本轮没有实时岗位访问、R-JD、A队列候选、LinkedIn更新、CV公开、R-APP、招聘方联系或真实回执；全部保持P/N，外部动作调用数为0。
- ROS 2/LLM/VLM/API/机器人运行与D04求职材料不是同一观察面；即使本地工具存在，仍无W09真实链raw，保持P。
- 双轨英语卡只生成；本地播放、字幕、90秒转型口述和80～120词日志未执行，保持P/N。

### 0.3 材料、岗位事实与外部动作边界

```text
CV/LinkedIn/job-matrix templates present = S
CareerTests synthetic behavior = M
current real JD and verified queue = P
published CV / LinkedIn update = P/N
actual application + private receipt = P
validator/tutorial -> external submission/contact = 0（本轮实际）
```

“外部调用为0”不证明未来浏览器、插件或人工动作安全；任何真实提交都必须由本人最终确认并保存私有回执。

### 0.4 实测汇总

| 实验 | 对应单元 | 是否实测 | 结果与限制 |
|---|---:|---:|---|
| CareerTests | 5～10 | M | 9/9；只覆盖合成记录 |
| 全量Fallback | 1、3、10 | M | 39/39；不等于职业事实 |
| 静态Gate/compileall | 1、5、10 | S | 8文件、unsafe=0、exit 0 |
| CV/LinkedIn/矩阵模板 | 1～10 | S | 本地模板，不是个人定稿或公开材料 |
| Career动态红灯 | 5～10 | RED/M | 倒序日期、SAMPLE直登、第6条 |
| Career静态合同缺口 | 5、9、10 | RED/S | bool门、trusted attestation、private receipt缺失 |
| 真实JD与3～5候选 | 6～8、10 | P | 未访问原始岗位页 |
| LinkedIn/CV发布/投递 | 4、9、10 | P/N | 本轮外部调用为0 |
| 英语主动输出 | 3、4、10 | P/N | 未播放、未口述、未写日志 |

> 当前结论：参考CareerTests为9项M、材料模板为S，但动态红灯和静态合同缺口使Career validator保持RED；真实岗位、公开材料与投递均为P/N，Career Gate=`partial/P`。"""
D04_UNITS = (
    Unit(1, "证据到账面声明的可追溯映射", "简历动词像支票：写得越有力，越要能兑出对应证据",
         "本地CV/LinkedIn/证据账本模板存在，static与39项参考结果可定位；这些模板尚含占位符，也没有学员个人事实核对。",
         "证明可把claim、evidence_id、artifact、level、limitation建成确定性记录。", "不证明模板里的五年/三年经历、技能、公司、日期或测试数字属于学员，也不证明材料已公开。",
         "先冻结事实与证据，再写职业措辞；找不到artifact的强动词必须删除或降级。", "事实来源 → evidence ID → claim强度 → limitation → 人工确认。", "文风不能增强事实，模板更不能替本人作证。",
         "flow", "职业声明的五元追踪", "项目事实沿证据ID与限制进入本地候选材料", (("Fact", "本人核对", "项目/经历分账"), ("Evidence", "path+level", "能现场打开"), ("Claim", "动作+边界", "强度匹配"), ("Review", "limitation", "本地草稿")),
         "先写expert再倒找证据", "Java：record Claim冻结字段；事实仍需人工来源", "证据化Claim最小Gate", "python",
         (("def valid_claim(text, evidence_id, artifact, level, limitation):", "把五个不可缺字段放进同一纯函数。", "散落检查会让某个强动词无证据漏过。"), ("    if not all((text, evidence_id, artifact, limitation)):", "任何空字段都使声明不可公开。", "默认补值会虚构个人事实。"), ("        return False", "失败关闭，不自动润色。", "继续生成会把P写成完成。"), ("    return level in {'M', 'S', 'P'}", "当前本地材料只允许已定义观察面。", "接受expert等自由等级会失去口径。")),
         (("Claim", "frozen dataclass", "record"), ("Evidence ID", "str+Path", "value object"), ("Gate", "pure function", "Validator"), ("不等价", "路径存在≠内容支持", "record也不核实经历")),
         ("抽取模板每个强动词，建立证据ID和限制；个人占位符保持未确认。", "把P级ROS陈述改成deployed，Gate应失败；恢复pending并用diff确认。")),
    Unit(2, "一页英文CV的信息预算与事实冻结", "一页纸像小型缓存：空间有限，先淘汰重复，不淘汰事实边界",
         "`CV_ONE_PAGE_EN_TEMPLATE.md`本地存在，包含Summary、Skills、Project、Experience、Education、Languages和检查清单；本轮未填个人信息、未导出PDF、未渲染页数。",
         "证明参考模板具有一页CV所需的信息结构，记S。", "不证明它实际只有一页、字号可读、链接有效、日期准确或学员已完成v1。",
         "空间不足先删重复和无证据技能，不删真实日期、Pending和限制。", "事实冻结 → 章节预算 → 项目证据 → PDF渲染 → 人工复核。", "文本行数只是候选预算，真正一页必须看渲染结果。",
         "compare", "一页CV四类预算", "摘要、证据、经历与Pending平级竞争有限空间", (("Summary", "2–3行", "背景+目标"), ("Project", "3–4 bullets", "证据最强"), ("Experience", "日期/责任", "不得猜"), ("Pending", "运行缺口", "不能隐藏")),
         "缩小字体隐藏事实缺口", "Java：字符计数像预检；最终仍要渲染PDF人工验收", "一页候选预算片段", "python",
         (("sections = {'Summary': 4, 'Skills': 7, 'Project': 9, 'Experience': 16}", "用显式行预算发现内容膨胀。", "无预算会让技能堆砌挤掉经历。"), ("total_lines = sum(sections.values())", "从单一事实表计算总量。", "手写总数会随修改过期。"), ("candidate = total_lines <= 48", "只产生一页候选，不宣称PDF一页。", "把candidate命名verified会越级。"), ("assert candidate", "让超预算在本地预检可见。", "删除断言会用不可读字号补救。")),
         (("章节", "mapping", "Map<String,Integer>"), ("预算", "sum", "stream sum"), ("渲染", "外部人工", "PDF QA"), ("不等价", "48行≠一页", "字符数也不等于排版")),
         ("保留占位符生成本地草稿清单，不填未经核对的姓名、公司和日期。", "将Project扩到25行让预算断言变红；恢复后再标PDF渲染=P。")),
    Unit(3, "STAR与证据化Bullet的强度控制", "一条Bullet像测试报告摘要：动作、约束、结果和证据缺一就容易夸大",
         "参考CV模板给出Fallback项目Bullet和`ACTUAL_TEST_COUNT`占位符；39项fresh结果属于指导者对参考副本的M，不能自动写成学员个人成绩。",
         "证明参考工程可支持typed contract、bounded retry、idempotency与audit等有限项目事实。", "不证明生产ROI、真实机器人安全提升、客户规模、Siemens部署或学员亲自运行39项。",
         "把STAR压成Action + Object + Constraint + Result + Evidence，并给数字绑定来源。", "事实 → 强动词 → 工程约束 → 可测结果 → artifact。", "数字比形容词更需要证据；没有本人raw就不要把39写进个人Bullet。",
         "gate", "Bullet的五道事实门", "动作、对象、约束汇入结果与证据，缺项即拒绝", (("Action", "Built/Reviewed", "强度要准确"), ("Object", "mission flow", "具体对象"), ("Constraint", "fail closed", "工程判断"), ("Evidence", "raw+limitation", "数字可复核")),
         "用Improved safety 90%造ROI", "Java：Metric值对象携带value/unit/source；数字不能靠模型补全", "Bullet形式与数字来源Gate", "python",
         (("def bullet_ok(action, obj, constraint, result, evidence_id, metric_verified):", "把Bullet的语义部件显式输入。", "自由字符串难以审计缺项。"), ("    if not all((action, obj, constraint, result, evidence_id)):", "五项缺一即失败。", "默认空constraint会变成技术名词堆。"), ("        return False", "失败时不自动编造更好看的句子。", "自动补写会扩大事实。"), ("    has_number = any(ch.isdigit() for ch in result)", "识别需要额外来源的数字线索。", "漏数字门会接受虚构ROI。"), ("    return not has_number or metric_verified", "数字只有来源已核对才放行。", "把True默认传入会形同虚设。")),
         (("Bullet", "dataclass", "record"), ("Metric", "value+source", "Metric value object"), ("负测", "unittest", "JUnit"), ("不等价", "形式绿≠事实真", "Bean校验也不验ROI")),
         ("用不含数字的项目事实写三条草稿，每条指向代码/测试/README并标M/S限制。", "加入无法复核的90%并令metric_verified=False，断言应变红；恢复后保存diff。")),
    Unit(4, "LinkedIn、CV与README跨材料一致性", "三份材料像三个缓存副本：篇幅可以不同，核心事实不能分叉",
         "LinkedIn模板、CV模板与README本地存在，均把ROS/Nav2/hardware写为Pending；本轮没有登录LinkedIn、修改资料、公开CV或检查签出状态下链接。",
         "证明参考材料的目标措辞可用单一事实表对账，记S。", "不证明个人地点、经历日期、技能强度、可见性或公开页面已经一致。",
         "不同篇幅共享fact_id、approved value、source和reviewed_at，发布权始终留给本人。", "事实表 → CV摘要 → LinkedIn摘要 → README细节 → 差异报告。", "一致性检查只产本地报告，不能登录账号替人修资料。",
         "layers", "跨材料单一事实源", "事实表向三种篇幅投影，发布仍是人工边界", (("Fact table", "本人确认", "唯一来源"), ("CV", "一页压缩", "不得增强"), ("LinkedIn", "Headline/About", "本地草稿"), ("README", "完整证据", "Pending保留")),
         "CV写pending而LinkedIn写expert", "Java：immutable Map做diff；validator不得持有LinkedIn客户端", "事实键一致性片段", "python",
         (("FACTS = {'ros2_runtime': 'P', 'evidence': 'fallback-only'}", "冻结跨材料核心事实。", "各文件自行维护会出现强度漂移。"), ("def differences(material):", "只返回差异，不修改外部页面。", "自动修复会绕过本人确认。"), ("    return {key: (value, material.get(key)) for key, value in FACTS.items() if material.get(key) != value}", "逐键给出期望与实际，便于审计。", "只返回计数会隐藏哪个事实冲突。"), ("assert differences(dict(FACTS)) == {}", "固定一致样本的本地断言。", "没有基线时diff结果无法解释。")),
         (("事实表", "mapping", "immutable Map"), ("差异", "dict", "Map diff"), ("版本", "reviewed_at", "Instant/version"), ("不等价", "一致S≠公开页面", "本地对象也不证明账号状态")),
         ("比较三份本地模板的ROS证据、测试口径和日期占位符；未填项保持P。", "将LinkedIn草稿改成production ROS expert，diff应变红；恢复后确认未登录。")),
    Unit(5, "JobRecord十六字段与严格验证", "岗位记录像报关单：字段齐不够，日期、类型和SAMPLE身份也必须真实",
         "源码静态可见JobRecord恰好16字段，9项CareerTests通过；fresh倒序双日期探针形成动态红灯，`True`运行观察暴露显式bool类型门静态缺口。",
         "证明当前validator覆盖必填字符串、HTTP(S)外形、单个ISO日期、0～100比较、结果枚举与sample=DRAFT的已列路径。", "不证明skill_match是非bool整数、retrieved_at不早于发布日、URL语义是具体JD，或记录代表真实岗位；当前有RED/M。",
         "先验字段与类型，再验值域和跨字段关系，最后人工打开来源；三层不能互相替代。", "16字段形状 → 类型 → 值域 → 日期顺序 → 来源语义。", "9项绿色只覆盖已有断言；倒序日期动态红灯与bool静态类型缺口都必须阻断Career Gate。",
         "compare", "JobRecord四层门", "字段形状、类型、跨字段关系与来源事实分账", (("Fields", "16项", "static=S"), ("Types", "bool门缺失", "静态缺口S"), ("Relations", "date order缺", "RED/M"), ("Source", "真实JD", "当前P")),
         "用9/9宣布岗位记录完整", "Java：int不接Boolean但仍需LocalDate顺序与URI语义门", "关键字段摘录（完整16字段见career.py）", "python",
         (("@dataclass(frozen=True)", "冻结记录快照，避免筛选中原地漂移。", "可变Bean会让证据和决策不一致。"), ("class JobRecord:", "把岗位事实集中为明确合同。", "使用自由dict会吞掉拼写漂移。"), ("    company: str", "公司字段必填但不能推断雇主关系。", "空值或渠道误当雇主会污染事实。"), ("    role_url: str", "保存具体岗位候选URL。", "只存搜索页无法形成R-JD。"), ("    jd_published_date: str", "与检索日期共同构成双日期合同。", "缺发布日期无法判断时序。"), ("    retrieved_at: str", "与发布日期分开记录检索时点。", "缺顺序门会接受时间倒置。"), ("    skill_match_percent: int", "目标应是非bool整数0～100。", "Python bool属于int，当前validator会误收。"), ("    application_result: str", "冻结状态词表入口。", "自由字符串会把READY写成已投。"), ("    sample: bool = False", "显式区分示例与真实候选。", "仅靠公司名SAMPLE仍可被false绕过。")),
         (("记录", "frozen dataclass", "record"), ("日期", "date.fromisoformat", "LocalDate"), ("URL", "urlparse", "URI"), ("不等价", "bool是int子类", "Java boolean不能赋int但仍需业务门")),
         ("运行9项CareerTests；倒序日期记动态RED/M，bool运行观察归入显式类型门静态缺口S。", "把True和倒序日期加入参数化负测；当前应变红，恢复测试文件而不伪造通过。")),    Unit(6, "真实JD的来源、双日期与SAMPLE边界", "搜索摘要像橱窗海报：只有打开具体岗位页并记下时间，才知道货还在不在",
         "本轮没有访问实时岗位页，`TARGET_JOB_MATRIX_SAMPLE.csv`只有三条SAMPLE；fresh倒序日期探针仍通过。公司名SAMPLE但sample=false进入READY仅作附加语义观察S/P，不计canonical红灯数。",
         "证明SAMPLE模板字段可供本地Schema练习，记S/M。", "不证明任何当前岗位存在、公司是雇主、JD日期/薪资/准证真实，或SAMPLE语义能靠一个bool完全防伪；R-JD=P。",
         "岗位是时效性外部事实；必须由本人打开原始JD、保存双URL与双日期，未知就写UNKNOWN—VERIFY。", "搜索入口 → 具体JD → published → retrieved → 人工语义核验。", "离线模板永远不计岗位数量；倒序日期与Register直登是canonical动态红灯，SAMPLE-name语义观察另记S/P。",
         "timeline", "从搜索入口到R-JD", "每一步增加可核对事实，未打开原始JD就停在P", (("Entry", "搜索入口", "不是岗位证据"), ("Role page", "具体URL", "本轮未打开"), ("Dates", "发布+检索", "顺序当前缺"), ("R-JD", "本人保存raw", "当前P")),
         "为凑20行编造公司岗位", "Java：LocalDate顺序易验；网页语义仍须本人读取", "真实岗位事实门目标片段", "python",
         (("def jd_ready(record, opened_original_page):", "把结构记录与人工来源事实同时输入。", "只看CSV会把SAMPLE冒充实时岗位。"), ("    if record.sample or not opened_original_page:", "SAMPLE或未打开原页直接失败关闭。", "漏sample门会把模板计入A队列。"), ("        return False", "不自动补公司、日期或雇主。", "自动补值会制造R-JD。"), ("    return record.jd_published_date <= record.retrieved_at", "跨字段检查双日期顺序。", "当前validator缺此门并已被红探针证实。")),
         (("日期", "date", "LocalDate"), ("URL", "urlparse", "URI"), ("来源", "人工打开", "human review"), ("不等价", "HTTP格式≠具体JD", "URI合法也不证明岗位存在")),
         ("仅用SAMPLE表验证字段，不计真实岗位；真实检索留给学习者当天本人。", "把retrieved_at设早于published，目标Gate应失败；当前参考红灯保留在账本。")),
    Unit(7, "must-have匹配与Unknown处理", "匹配率像考试分数：必须知道分子分母，不能看关键词出现次数猜分",
         "CareerTests覆盖59拒绝与72接受，但`career.py`直接信任传入百分比，不从required/evidence skills计算；fresh `True`被当作1接收且未报类型错。本轮没有真实JD技能拆分。",
         "证明低于60的已列整数样本进入REJECT，Unknown现实字段进入RESEARCH。", "不证明72由must-have逐项复算、preferred被排除、技能等价正确或bool已拒绝；真实匹配P。",
         "保存must-have分子/分母和每项evidence ID；preferred不进分母，Unknown不自动READY。", "拆must-have → 人工等价判断 → 集合交集 → 百分比 → 现实字段门。", "百分比是审计结果，不是调用方可以随手填写的营销数字。",
         "gate", "匹配率的三道门", "需求、证据与现实Unknown合取后才进入队列", (("Must-have", "逐条拆分", "preferred排除"), ("Evidence", "每项ID", "pending不计"), ("Percent", "分子/分母", "bool当前漏过"), ("Reality", "UNKNOWN", "进入RESEARCH")),
         "关键词多就算高匹配", "Java：Set交集后用BigDecimal/整数规则；不要信任外部percent", "must-have计算目标片段", "python",
         (("def match_percent(required, evidenced):", "从两个明确集合计算，不接预填百分比。", "直接信任CSV数字会被人为抬高。"), ("    if not required:", "空分母不是100%，必须拒绝。", "空集合放行会制造完美匹配。"), ("        raise ValueError('must-have list is empty')", "稳定异常说明缺少JD事实。", "返回0会掩盖数据不完整。"), ("    matched = len(set(required) & set(evidenced))", "只计算有证据的must-have交集。", "把preferred加入会扭曲分母。"), ("    return matched * 100 // len(set(required))", "采用明确整数下取整规则。", "浮点与四舍五入未冻结会导致队列漂移。")),
         (("集合", "set/frozenset", "Set"), ("比例", "整数规则", "BigDecimal/int"), ("Unknown", "sentinel", "sealed result"), ("不等价", "bool会当int", "Java仍需拒绝调用方伪造percent")),
         ("用一份SAMPLE列出must-have分子/分母并手算，不把ROS目标能力算已满足。", "传入空required和bool百分比，目标负测应失败；保留当前红灯直到实现修复。")),
    Unit(8, "A/B/C方向、现实约束与加班底线", "岗位队列像分诊台：方向相近不等于资料完整，高薪也不能覆盖硬性否决",
         "9项CareerTests动态覆盖Unknown→RESEARCH、chronic overtime→REJECT、59→REJECT和合成72→READY；这些记录并非实时JD，也没有A/B/C方向字段或3～5候选。",
         "证明当前有序规则在已列合成样本上可复现。", "不证明准证、薪资、on-call、雇主关系或文化事实，也不证明READY岗位真实存在；Career Gate仍partial/P。",
         "方向A/B/C与决策READY/RESEARCH/REJECT是两个维度；veto先于分数，Unknown留待核实。", "SAMPLE门 → 长期加班veto → 60%门 → Unknown → READY候选。", "技术测试绿只说明规则可运行，不会生成一个真实好岗位。",
         "flow", "岗位队列的有序决策", "SAMPLE、veto、匹配与Unknown按顺序收敛为候选状态", (("SAMPLE", "只做Schema", "SAMPLE_ONLY"), ("Veto", "长期加班", "直接REJECT"), ("Match", "must-have≥60", "仍非事实"), ("Unknown", "现实字段", "RESEARCH")),
         "用综合分抵消长期加班", "Java：Chain of Responsibility返回reasons；职业底线由本人设定", "参考decide_job核心门序", "python",
         (("if record.sample:", "SAMPLE在所有分数前拦截。", "晚检查会计入真实候选。"), ("    return JobDecision('SAMPLE_ONLY', ('replace every SAMPLE field',))", "结果明确要求替换全部示例。", "返回READY会诱导投递模板。"), ("if 'chronic' in record.overtime_oncall.casefold():", "明确长期加班执行硬否决。", "高匹配分会覆盖个人底线。"), ("    return JobDecision('REJECT', ('chronic overtime risk',))", "保留稳定排除原因。", "只返回低分会丢事实依据。"), ("if record.skill_match_percent < 60:", "冻结must-have最低门槛。", "临时降低会为凑数量放水。"), ("    return JobDecision('REJECT', ('must-have match below 60%',))", "将阈值失败与现实未知分开。", "混成RESEARCH会浪费后续时间。")),
         (("规则链", "ordered if", "rule chain"), ("原因", "tuple", "immutable reasons"), ("方向", "另建Enum", "separate enum"), ("不等价", "READY合成≠真实岗位", "规则引擎绿也不等于Career Gate")),
         ("复跑Unknown、加班、59三个测试并明确它们是合成M；真实候选数仍0。", "把sample门移到分数后，SAMPLE 90应错误READY并让负测变红；恢复顺序。")),
    Unit(9, "版本、私有Tracker、去重与回执", "READY像装好信封，SUBMITTED必须是本人投进邮箱并拿到私有回执",
         "CareerTests证明同company+URL第二次登记拒绝、READY不能登记；fresh探针却证明sample=true+SUBMITTED可绕validate直接登记，第6条也被接受。源码没有可信本人提交attestation、private receipt或最大5条门。",
         "证明当前单进程集合能阻止同键第二次add，并拒绝非SUBMITTED状态。", "不证明SAMPLE隔离、3～5上限、本人点击、可信提交时间、私有回执、并发/持久化去重或真实投递；当前RED/M+RED/S。",
         "READY到SUBMITTED是外部人工权限边界；登记前必须重新validate并验证attestation/receipt，公开仓库不存回执。", "版本冻结 → 人工提交 → attestation+receipt → 私有登记 → 去重/上限。", "字符串SUBMITTED不是事实；没有本人证明和私有回执就没有R-APP。",
         "gate", "从READY到R-APP的硬门", "状态、本人证明与私有回执合取后才允许私有登记", (("READY", "预检候选", "不是提交"), ("Human", "本人最终点击", "可信attestation"), ("Receipt", "private ref", "不得公开"), ("Register", "去重+上限", "当前缺门")),
         "READY自动变SUBMITTED", "Java：数据库unique只防重复；不能证明本人点击或回执真实", "当前ApplicationRegister核心片段", "python",
         (("def add(self, record):", "公开入口当前只接record，没有trusted context。", "调用方可伪造SUBMITTED字符串。"), ("    if record.application_result != 'SUBMITTED':", "至少拒绝READY等未提交状态。", "删除会把预检直接登记。"), ("        raise ValueError('only SUBMITTED records enter the register')", "稳定异常保护状态门。", "返回False可能被忽略。"), ("    key = (record.company.casefold().strip(), record.role_url.strip())", "按冻结公司规范名和URL构造去重键。", "只按公司会误挡多个岗位。"), ("    if key in self._keys:", "检查单进程重复。", "没有检查会重复登记。"), ("        raise ValueError('duplicate application')", "重复失败不改变集合。", "静默覆盖会丢第一份版本。"), ("    self._keys.add(key)", "当前无validate、sample、上限、attestation和receipt门。", "因此SAMPLE与第6条红探针可穿透。")),
         (("去重", "set", "Set/unique index"), ("attestation", "外置trusted context", "authenticated command"), ("回执", "private ref", "secure store reference"), ("不等价", "set单进程≠事务", "unique约束也不证明真人提交")),
         ("复跑重复/READY测试，并单列SAMPLE直登与第6条红探针；真实提交数保持0。", "直接add(sample+SUBMITTED)应在目标测试变红；恢复探针脚本并不修改真实Tracker。")),
    Unit(10, "综合Career Gate与零外部行动", "Career Gate像机场登机口：技术证件、岗位事实和本人动作必须分别核验",
         "全量39项、CareerTests 9项、static与compileall均绿，但Career canonical动态红灯3类、静态缺口3类仍在；真实JD、CV发布、LinkedIn更新、投递和回执均未发生。",
         "证明本地参考规则与模板可用于教学和故障注入。", "不证明Career validator完整、存在12～20条已验R-JD池、3～5高匹配候选、3～5条R-APP或材料已由本人核对；Career Gate=`partial/P`。",
         "Technical Gate、Material Gate与Career Gate分开判定；任何分数都不能把SAMPLE、红灯或缺回执平均掉。", "Technical M/S → Material S/P → Career R-JD/R-APP → 人工决定。", "今天的合格出口是本地材料草稿和问题清单，不是求职行动完成。",
         "gate", "Technical、Material、Career三门", "三门分别保存结果，红灯使Career保持partial/P", (("Technical", "39项+static", "M/S且有红灯"), ("Material", "模板草稿", "S/P"), ("Career", "R-JD/R-APP", "当前P"), ("Outcome", "LOCAL_ONLY", "外部调用0")),
         "Technical绿就自动投递", "Java：三个Decision对象不可求平均；外部Client不注入validator", "正式Career Gate与D04本地材料门片段", "python",
         (("def formal_career_gate(technical, evidence, gaps):", "消费强类型已验CareerEvidence与CareerGaps。", "裸计数和总布尔可伪造PASS。"), ("    named_gaps = (gaps.reversed_date_ready, gaps.sample_bypass_register, gaps.sixth_application_accepted, gaps.bool_type_gate_missing, gaps.trusted_attestation_missing, gaps.private_receipt_missing)", "六个命名缺口严格列出。", "opaque career_reds会吞掉具体红灯。"), ("    if technical != 'PASS' or any(named_gaps):", "技术强制门与六缺口先否决。", "分数不能抵消Career合同红灯。"), ("        return 'CAREER_RED'", "红灯状态稳定返回。", "继续计数会制造假候选。"), ("    pool_ok = 12 <= evidence.r_jd_pool <= 20", "先验12～20条已验当前JD池。", "只看3条候选会漏研究池。"), ("    candidates_ok = 3 <= evidence.high_match_r_jd <= 5", "再验3～5高匹配R-JD。", "SAMPLE或低匹配不能进入。"), ("    apps_ok = 3 <= evidence.r_app_submitted <= 5", "真实R-APP数量单独成门。", "READY不能冒充提交。"), ("    proof_ok = evidence.trusted_attestation_ok and evidence.private_receipt_ok", "本人最终点击与私密回执合取。", "字符串SUBMITTED不自证。"), ("    return 'HUMAN_REVIEW' if all((pool_ok, candidates_ok, apps_ok, proof_ok)) else 'PARTIAL_P'", "全部满足也只进入人工复核。", "代码不能替人决定外部事实。"), ("def d04_local_material_gate(material, applications):", "D04本日范围门与正式Career分开。", "把零投递混入Career完成逻辑会自相矛盾。"), ("    return material == 'REVIEWED' and applications == 0", "只证明本地材料已审且外部写为0。", "True绝不等于Career Gate PASS。")),
         (("多门", "separate results", "sealed Decisions"), ("红灯", "non-empty list", "violations"), ("外部动作", "calls=0", "no connector"), ("不等价", "Technical≠Career", "build green≠application")),
         ("用当前强类型账本运行formal Gate应返回CAREER_RED；local material gate可为True，但明确不等于Career PASS。", "遗漏任一named gap时正式门负测应变红；把local applications设1也必须拒绝并保持外部动作0。")),
)

D04_QUICK = """# 速查卡：W09-D04 简历v1、LinkedIn与目标岗位矩阵

## 1. 最诚实的证据状态

```text
CareerTests=9/9, synthetic M
reference tests=39/39, M
static gate=8 files/unsafe0, S
CV/LinkedIn/job templates=local S
career dynamic reds=3: reversed_date_ready, sample_bypass_register, sixth_application_accepted
career static gaps=3: explicit bool gate, trusted attestation, private receipt
real JD / A queue / LinkedIn update / CV publication / R-APP=P/N
English playback/speaking/log=P/N
```

## 2. 核心风险与实现映射

| 风险 | 目标处理 | 当前证据 |
|---|---|---|
| 强动词无证据 | claim→artifact→limitation | 模板S |
| 数字/ROI虚构 | metric source硬门 | 本人事实P |
| 倒序日期穿透 | 日期顺序硬门 | RED/M |
| SAMPLE冒充岗位 | 原始JD+双日期+人工语义 | R-JD=P |
| READY冒充SUBMITTED | attestation+private receipt | 合同缺口S |
| 第6条仍登记 | 3～5上限+事务登记 | RED/M |

## 3. 工程铁律

1. 每个强动词都要能打开证据，模板不能替本人作证。
2. JobRecord先验字段/类型，再验跨字段关系，最后验来源事实。
3. must-have按分子/分母计算，preferred和pending不抬分。
4. READY只是候选；R-APP必须有本人点击、可信时间和私有回执。
5. Technical Gate、Material Gate、Career Gate永远分账。

## 4. 常见错误

| 错误 | 正确处理 |
|---|---|
| 9项绿写成真实岗位矩阵 | 只称合成validator M |
| SAMPLE公司名但sample=false就放行 | 加来源语义与人工核验 |
| 60%由调用方随手填 | 保存must-have分子/分母 |
| 签证薪资on-call靠猜 | UNKNOWN—VERIFY→RESEARCH |
| SUBMITTED字符串写成真实投递 | attestation+private receipt |

## 5. 关键命令

```bash
python3 -m unittest tests/test_career.py -v
python3 -m unittest discover -s tests -v
python3 scripts/validate_static.py
python3 -m compileall -q audit.py career.py contracts.py demo.py pipeline.py tests scripts
```

## 6. 导师最后追问

1. 为什么artifact路径存在仍不足以支持Bullet？
2. 一页CV的文本预算与PDF一页证据有什么区别？
3. Python中True为什么会穿过整数范围门？
4. published/retrieved双日期为什么必须验顺序？
5. READY、SUBMITTED、R-APP分别由谁确认？
6. Technical测试全绿为什么不能放行Career Gate？

## 7. 本机实测对账

| 项目 | 结果 | 等级 |
|---|---|---|
| CareerTests | 9/9 | M |
| 全量参考 | 39/39 | M |
| Static/compileall | 8文件、unsafe0、exit0 | S |
| Career动态探针 | 3类canonical错误接受 | RED/M |
| Career合同审查 | bool门/attestation/receipt缺失 | RED/S |
| 实时JD/投递/公开材料 | 无raw | P/N |

## 8. 尚未证明与下一步

尚未证明：学员事实核对；一页PDF渲染；公开LinkedIn/CV；12～20条当前R-JD池、3～5个高匹配候选；准证/薪资/on-call事实；3～5条本人R-APP、可信时间和私有回执；真实机器人/ROS运行；90秒口述与英文日志。

**唯一P0：** 先写参数化`test_formal_career_gate_rejects_each_named_gap`，逐一翻转canonical三动态与三静态缺口，任一缺口都必须先红并拒绝；修复前D04只交付本地草稿与问题清单，Career Gate保持`RED/partial/P`。"""
if __name__ == "__main__":
    write_document("W09_D03_agent_draft.md", D03_HEADER, D03_UNITS, D03_QUICK, 3)
    write_document("W09_D04_agent_draft.md", D04_HEADER, D04_UNITS, D04_QUICK, 4)