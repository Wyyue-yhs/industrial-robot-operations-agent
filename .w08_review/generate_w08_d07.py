from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from xml.sax.saxutils import escape


OUT = Path(r"/mnt/c/Users/Administrator/.codex/visualizations/2026/08/10/019fea36-8d46-7153-a742-904d87b73cd1/W08_D07_agent_draft.md")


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
    code: tuple[tuple[str, str, str], ...]
    java_rows: tuple[tuple[str, str, str], ...]
    experiments: tuple[str, str]


COLORS = (
    ("#E6F1FB", "#185FA5", "#0C447C"),
    ("#EAF3DE", "#3B6D11", "#27500A"),
    ("#FAEEDA", "#BA7517", "#633806"),
    ("#EEEDFE", "#534AB7", "#3C3489"),
)


def t(x: int, y: int, value: str, *, size: int = 11, fill: str = "#2C2C2A", anchor: str | None = None, weight: int | None = None) -> str:
    attrs = [f'x="{x}"', f'y="{y}"', f'font-size="{size}"', f'fill="{fill}"']
    if anchor:
        attrs.append(f'text-anchor="{anchor}"')
    if weight:
        attrs.append(f'font-weight="{weight}"')
    return f"<text {' '.join(attrs)}>{escape(value)}</text>"


def visual(unit: Unit) -> str:
    risk_text = unit.risk
    footer_text = unit.footer
    if unit.n == 4:
        footer_text = "Java：先冻结并校验参数，再读可信Context；Policy/Audit必需"
    elif unit.n == 5:
        risk_text = "身份字符串≠认证；窄scope≠完整授权；Resume须重验"
    out = ['<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">']
    out += [f"<title>{escape(unit.visual_title)}</title>", f"<desc>{escape(unit.visual_desc)}</desc>"]
    marker = f"w08d07u{unit.n}a"
    if unit.visual_kind in {"flow", "gate", "timeline"}:
        out.append(f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>')
    out.append(t(40, 26, unit.visual_title, size=14, weight=500))
    if unit.visual_kind in {"compare", "flow"}:
        xs = (40, 196, 352, 508)
        widths = (140, 140, 140, 132)
        for i, (title, line1, line2) in enumerate(unit.nodes):
            bg, stroke, fg = COLORS[i]
            out.append(f'<rect x="{xs[i]}" y="44" width="{widths[i]}" height="76" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>')
            cx = xs[i] + widths[i] // 2
            out += [t(cx, 68, title, size=12, fill=fg, anchor="middle", weight=500), t(cx, 89, line1, fill=stroke, anchor="middle"), t(cx, 107, line2, fill=stroke, anchor="middle")]
            if unit.visual_kind == "flow" and i < 3:
                out.append(f'<line x1="{xs[i] + widths[i] + 2}" y1="82" x2="{xs[i + 1] - 4}" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>')
        out.append('<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>')
        out += [t(60, 170, f"❌ {unit.risk}", size=12, fill="#633806", weight=500), t(60, 190, "失败关闭：缺证据时保持P；失败路径不得留下越权副作用", fill="#7A5A1E")]
        out.append('<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>')
        out += [t(60, 250, footer_text, size=12, fill="#3C3489", weight=500), t(60, 270, f"D07-U{unit.n}：箭头只表示真实顺序；平级图不制造升级关系", fill="#534AB7")]
    elif unit.visual_kind == "layers":
        ys = (44, 90, 136, 182)
        for i, (title, line1, line2) in enumerate(unit.nodes):
            bg, stroke, fg = COLORS[i]
            out.append(f'<rect x="40" y="{ys[i]}" width="600" height="36" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>')
            out += [t(60, ys[i] + 23, title, size=12, fill=fg, weight=500), t(210, ys[i] + 23, f"{line1}；{line2}", fill=stroke)]
        out.append('<rect x="40" y="240" width="600" height="44" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>')
        out += [t(60, 258, f"❌ {unit.risk}", size=12, fill="#633806", weight=500), t(60, 276, unit.footer, fill="#7A5A1E")]
    elif unit.visual_kind == "gate":
        xs = (40, 242, 444)
        for i, (title, line1, line2) in enumerate(unit.nodes[:3]):
            bg, stroke, fg = COLORS[i]
            out.append(f'<rect x="{xs[i]}" y="48" width="156" height="64" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>')
            out.append(t(xs[i] + 78, 72, title, size=12, fill=fg, anchor="middle", weight=500))
            if unit.n == 5 and i == 0:
                out += [t(xs[i] + 78, 90, line1, fill=stroke, anchor="middle"), t(xs[i] + 78, 105, line2, fill=stroke, anchor="middle")]
            else:
                out.append(t(xs[i] + 78, 94, f"{line1} {line2}", fill=stroke, anchor="middle"))
            out.append(f'<line x1="{xs[i] + 78}" y1="114" x2="340" y2="150" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>')
        bg, stroke, fg = COLORS[3]
        title, line1, line2 = unit.nodes[3]
        out.append(f'<rect x="220" y="154" width="240" height="52" rx="12" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>')
        out += [t(340, 177, title, size=12, fill=fg, anchor="middle", weight=500), t(340, 196, f"{line1}；{line2}", fill=stroke, anchor="middle")]
        out.append('<rect x="40" y="228" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>')
        out += [t(60, 250, f"❌ {risk_text}", size=12, fill="#633806", weight=500), t(60, 270, unit.footer, fill="#7A5A1E")]
    else:  # timeline
        ys = (44, 94, 144, 194)
        for i, (title, line1, line2) in enumerate(unit.nodes):
            bg, stroke, fg = COLORS[i]
            out.append(f'<rect x="40" y="{ys[i]}" width="600" height="34" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="0.5"/>')
            out += [t(60, ys[i] + 22, title, size=12, fill=fg, weight=500), t(210, ys[i] + 22, f"{line1}；{line2}", fill=stroke)]
            if i < 3:
                out.append(f'<line x1="340" y1="{ys[i] + 36}" x2="340" y2="{ys[i + 1] - 3}" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>')
        out += [t(40, 260, f"❌ {unit.risk}", size=12, fill="#633806", weight=500), t(40, 281, unit.footer, fill="#534AB7")]
    out.append("</svg>")
    return "\n".join(out)


UNITS = (
    Unit(
        1,
        "60～90分钟时间盒与证据等级",
        "周日像关账：看凭证、记缺口、到点锁门",
        "指导者在Ubuntu 24.04 WSL、Python 3.12.3中fresh运行W08参考副本：57/57、failure/error/skip=0、exit 0，记M；17个Python文件静态问题0与compileall exit 0，记S。学习者计时、复盘和停工未发生。",
        "证明当前标准库/Fake合同可复现，并能区分动态Mock证据与静态证据。",
        "不证明学习者遵守90分钟，也不证明LangGraph、LLM/VLM、Agent API、ROS Action或机器人运行；这些保持P/N。",
        "先冻结证据词汇和停止条件，再看任何漂亮的测试数字。",
        "记录主体 → 校验raw → 分配M/S/R/P/N → 到点停止。",
        "57个绿灯是离线合同凭证，不是机器人已经开动的钥匙。",
        "compare",
        "五级证据：名字相近，证明范围不同",
        "M、S、R与P/N按观察面平级比较；57项不能升级ROS运行",
        (("M", "Fake/Mock动态", "57/57"), ("S", "静态/编译", "17文件 issues=0"), ("R-*", "真实观察面", "W08链未发生"), ("P/N", "待验收/未做", "英语与学习者")),
        "把57/57写成真实Agent–ROS闭环",
        "Java对照：测试报告像JUnit凭证；环境标签和raw仍必须同单保存",
        "证据门核心片段；依赖结构化EvidenceRow",
        (
            ("def evidence_level(row):", "用纯函数把证据判定集中，避免各段文字自行升级。", "散落判断会让同一raw出现多个等级。"),
            ("    if row.runtime_raw and row.exit_code == 0:", "真实运行必须同时有raw和进程成功。", "只看截图或工具路径会产生假R。"),
            ("        return row.runtime_level", "返回具体R-APP/R-ROS等观察面，而不是模糊R。", "只写R会掩盖缺失链路。"),
            ("    if row.fake_tests and row.failures == row.errors == row.skips == 0:", "Fake动态结果要求失败、错误、跳过都为0。", "漏skip会把未执行当通过。"),
            ("        return 'M'", "Mock/Fake只能升级到M。", "升级为R会超过证据范围。"),
            ("    if row.static_raw and row.static_exit == 0:", "静态检查单独成门。", "把S与M混写会抹掉动态缺口。"),
            ("        return 'S'", "静态证据明确停在S。", "语法绿不等于行为正确。"),
            ("    return 'P'", "缺关键观察面时失败关闭。", "默认PASS会奖励缺证据。"),
        ),
        (("57项raw", "保存命令/exit/计数", "JUnit XML+构建日志"), ("证据枚举", "字符串/Enum", "enum Evidence"), ("停止条件", "monotonic deadline", "Duration+Clock"), ("不等价", "pytest/unittest绿≠真实平台", "JUnit绿也≠生产链")),
        ("复跑57项、static和compileall，保存环境、命令、退出码与raw哈希；再用函数确认等级分别为M/S/S。", "故意把R-ROS设为真但不给Goal/Feedback/Result raw，门应返回P；恢复字段并用diff确认。"),
    ),
    Unit(
        2,
        "WorkstationStatus到Mission候选的只读边界",
        "报警单像门卫转来的线索：可以建议巡检，不能自己派车",
        "57项中Mission合同动态覆盖自由文本只作数据、额外cmd_vel字段拒绝、未知站点和过期任务拒绝；W07状态到W08 Mission的完整接线没有专项端到端测试。",
        "证明W08 Mission解析器能拒绝低层字段，并把UntrustedFreeText与Mission类型分开。",
        "不证明W07的11字段状态已真实进入W08，也不证明freshness/quality/event幂等在跨周边界再次执行；完整连接为P。",
        "把状态、候选、Mission和执行分成四种类型，阻止一条告警直接变成动作。",
        "不可信状态 → 只读候选 → 可信请求形成Mission → 后续授权门。",
        "Candidate只回答“值得调查吗”，不回答“机器人现在去哪”。",
        "flow",
        "从状态线索到授权前Mission：每一步都缩小权限",
        "W07状态只读进入候选；可信身份形成Mission；执行仍在后续门之后",
        (("状态", "11字段/不可信", "quality+time"), ("Candidate", "只建议巡检", "无Pose/工具"), ("Mission", "严格11字段", "可信actor上下文"), ("授权门", "RBAC+Approval", "未过不执行")),
        "让ALARM或Prompt直接生成navigate_to调用",
        "Java对照：Optional候选不是Command；record不可变也不自动赋予可信性",
        "跨周入口教学核心片段；依赖validated_status与trusted_request",
        (
            ("def propose_candidate(status, now):", "函数名只承诺候选，限制职责。", "叫dispatch会诱导越层调用。"),
            ("    if status.quality != 'GOOD':", "质量门先于业务判断。", "新鲜BAD数据也会触发任务。"),
            ("        return None", "不可信质量无副作用结束。", "抛到模型重试可能扩大输入攻击面。"),
            ("    if status.source_timestamp > now or (now - status.source_timestamp).total_seconds() > 30:", "同时拒绝未来时钟和陈旧状态。", "只查过旧会接受未来数据。"),
            ("        return None", "时间失败仍不创建request_id。", "提前分配ID会留下孤儿任务。"),
            ("    if status.operating_state != 'ALARM':", "只有冻结业务条件才提案。", "自由文本理由会成为隐式策略。"),
            ("        return None", "正常状态不制造任务。", "默认候选会造成无谓导航。"),
            ("    return InspectionCandidate(status.station_id, status.event_id)", "只携带受控站点和来源事件。", "加入Pose/速度会跨越Gateway目录。"),
        ),
        (("GOOD+ALARM", "产生候选，不执行", "Optional<Candidate>"), ("同event重投", "入口幂等待补跨周专测", "dedupe service"), ("陈旧/UNCERTAIN", "返回None且无Mission", "guard clause"), ("不等价", "frozen不等于可信", "record也需认证来源")),
        ("构造GOOD/ALARM和BAD/ALARM两份状态，确认只有前者产生Candidate且对象不含Pose。", "删除quality门并运行BAD用例，断言应变红；恢复后用diff确认没有额外字段。"),
    ),
    Unit(
        3,
        "Mission状态机与Planner/Executor/Reflector所有权",
        "模型是参谋，不是记账员、执行员或验收员",
        "Mission与Planner测试动态覆盖显式成功链、非法/未知状态拒绝、严格JSON、站点匹配和有限Reflector；真实LangGraph未安装，Planner没有网络LLM。",
        "证明参考状态机和MockLLM候选合同可执行，模型文本不能直接宣布终态。",
        "不证明checkpoint、interrupt/resume、真实LLM Function Calling、并发状态所有权或Action Result到Mission终态映射。",
        "把候选、授权执行、有限恢复和终态确认交给不同确定性组件。",
        "Planner只产候选 → Executor过门 → Reflector有限重试 → 终态只信执行结果。",
        "模型可以建议下一步，但不能拥有Mission状态和成功事实。",
        "layers",
        "四层所有权：候选、执行、恢复、终态互不越权",
        "分层图强调职责边界；层间数据向下传递但权限不会随文本扩张",
        (("Planner", "MockLLM→Candidate", "严格JSON"), ("Executor", "Registry后执行", "模型无Adapter"), ("Reflector", "RETRY有上限", "耗尽转HITL"), ("State owner", "显式转换", "终态来自Result")),
        "把模型输出的execute=true或“已完成”当成状态事实",
        "Java对照：Application Service拥有状态；LLM输出只是外部DTO",
        "参考实现核心片段；依赖MissionStatus与ALLOWED_TRANSITIONS",
        (
            ("def transition(self, next_status):", "状态变化只有一个入口。", "多入口会绕过白名单。"),
            ("    try:", "未知字符串需要稳定翻译。", "Enum异常会泄漏实现细节。"),
            ("        parsed_next = MissionStatus(next_status)", "先归一为封闭枚举。", "直接比较字符串会接受拼写漂移。"),
            ("    except ValueError as exc:", "只捕获预期解析失败。", "捕获全部异常会隐藏程序错误。"),
            ("        raise MissionError('unknown mission state') from exc", "保留原因链并失败关闭。", "默认RUNNING会触发误执行。"),
            ("    allowed = ALLOWED_TRANSITIONS.get(self.status)", "按当前可信状态取出边。", "按目标状态反查会反转规则。"),
            ("    if allowed is None or parsed_next not in allowed:", "未知当前态和非法边同时拒绝。", "终态可能被复活。"),
            ("        raise MissionError('forbidden transition')", "失败不生成新State。", "静默忽略会让调用方误以为成功。"),
            ("    return replace(self, status=parsed_next)", "copy-on-write保留旧快照。", "原地改写会破坏审计。"),
        ),
        (("状态值", "Enum+replace", "enum+record wither"), ("模型候选", "ToolCallCandidate", "外部DTO"), ("有限恢复", "attempt/max_attempts", "Retry policy"), ("不等价", "replace非数据库事务", "record也不持久化")),
        ("运行显式成功链和未知态用例，保存终态与异常；确认MockLLM标签为M。", "允许SUCCEEDED→RUNNING，终态复活测试应变红；恢复ALLOWED_TRANSITIONS并diff。"),
    ),
    Unit(
        4,
        "Tool Registry、可信Principal与RBAC",
        "Registry像机场安检：名字在名单上还不够，人、行李和许可都要对",
        "Tool测试13项动态覆盖五工具集合、别名归一化、未知/内部名称、Prompt伪身份、角色、审批布尔夹具和参数键拒绝；另有红探针证明Registry同key不同arguments没有冲突拒绝而返回首结果。源码审查还发现实际顺序为identity→role→argument keys，authorize后到handler前才复制可变arguments，且ToolRegistry没有独立Policy或AuditSink。",
        "证明候选名称、身份来源字符串门、RBAC和精确参数键集合的基础合同为M，也证明当前幂等缓存只按(tool_name,key)存在安全缺口；参数值域、授权顺序、TOCTOU、Policy与审计只得到缺口S。",
        "不证明参数值域、参数先冻结再授权、同一不可变快照贯穿检查与执行、Policy裁决、允许/拒绝审计或部署无旁路；也不证明幂等指纹绑定参数与Principal。后者已被fresh红探针证伪。",
        "目标门序是Registry → 冻结参数快照 → Schema键和值 → Principal → RBAC → Policy → Approval → 幂等 → Gateway；任何门失败都不调用handler。",
        "Canonical名称 → Registry存在 → freeze+Schema(keys+values) → Principal/RBAC → Policy/Approval → idempotency → Gateway。",
        "当前源码把identity/RBAC放在参数键前且晚复制arguments，这是TOCTOU静态红灯；Approval不能创造Registry不存在的能力。",
        "flow",
        "目标授权门序与当前实现红灯",
        "目标应先冻结并校验参数；当前源码先身份/RBAC、只验键且晚复制，并缺Policy与Audit",
        (("Registry", "精确五工具", "未知即拒绝"), ("freeze+Schema", "键+值+catalog", "当前仅键/晚复制"), ("Principal/RBAC", "认证后授权", "Prompt不是身份"), ("Policy/Approval", "当前策略+一次许可", "参考缺Policy/Audit")),
        "沿用当前identity→role→arguments顺序、晚复制可变Mapping，或同key换station仍返回缓存首结果",
        "Java对照：先Map.copyOf并校验键和值，再读SecurityContext；AuthorizationManager与AuditSink不能省略",
        "参考实现authorize核心片段；用于暴露当前顺序、只验键与布尔approval夹具，不把它当目标门序",
        (
            ("spec = self._specs.get(tool_name)", "只从显式Registry解析工具。", "动态import会扩大攻击面。"),
            ("if spec is None:", "未知工具单独失败。", "默认handler会绕过审计。"),
            ("    raise ToolPolicyError('unknown tool')", "未找到时不继续身份检查或执行。", "晚拒绝可能已产生副作用。"),
            ("if not principal.trusted:", "当前源码在参数Schema前先查身份；身份必须先于角色，但目标总门序应先冻结并验证不可信参数。", "沿用当前顺序会把脏参数带入认证/RBAC路径，并保留check/use窗口。"),
            ("    raise ToolPolicyError('untrusted or fake identity')", "稳定拒绝伪身份，但ToolRegistry没有AuditSink，异常本身不是审计。", "把异常当已审计会丢追溯证据。"),
            ("if principal.role not in spec.allowed_roles:", "当前源码用每工具角色白名单，但这一行仍发生在参数键和值检查之前。", "全局Admin shortcut会创造物理权限；顺序不改会违反题面参数先验。"),
            ("    raise ToolPolicyError('role is not authorized')", "越权不调用handler；仍需结构化拒绝审计。", "执行后回滚无法撤销机器人动作。"),
            ("if set(arguments) != set(spec.argument_keys):", "只证明参数键集合精确相等；没有值类型、长度、catalog，也尚未复制冻结。", "忽略speed/x/y会放过低层控制；键正确但值污染仍可能通过。"),
            ("    raise ToolPolicyError('tool arguments do not match allowlist')", "未知或缺失参数键失败，证据只能记精确键M。", "写成精确参数已验证会越过值域与TOCTOU证据。"),
            ("if spec.requires_approval and not approval_granted:", "这里只检查调用方传入布尔夹具，不是scope/expiry/consume后的不可伪造许可；独立Policy对象也不存在。", "把True当真实审批会让请求布尔绕过D04合同。"),
            ("    raise ToolPolicyError('valid approval is required')", "布尔缺失时handler调用为0；允许/拒绝仍没有AuditSink。", "先执行再审计已无法补救；无审计又不可追溯。"),
            ("return spec", "authorize本身不执行handler；但invoke稍后才dict(arguments)，仍有TOCTOU，且Policy/Audit未落地。", "把纯函数局部性质外推成完整安全门会掩盖晚复制和缺失组件。"),
        ),
        (("Registry", "dict+五项等值", "Map+Set.equals"), ("参数快照", "dict副本/只读映射", "Map.copyOf"), ("Policy/Audit", "当前缺失", "AuthorizationManager+AuditSink"), ("不等价", "精确键≠完整参数", "ConcurrentMap也需指纹冲突")),
        ("运行五工具等值、伪身份、未知参数键和handler=0用例；新增值域、参数先冻结及可变Mapping TOCTOU红测，并保存同key异参探针raw。", "保留当前identity→role→arguments且在authorize后才复制；门序/TOCTOU负测应变红，修复后确认Policy与Audit测试也进入Gate。"),
    ),
    Unit(
        5,
        "Approval Scope、有效期、单次消费与Resume",
        "审批像一次性登机牌：只对这趟任务、这个座位、这段时间有效",
        "ApprovalTests 8项动态覆盖identity_source字符串夹具、角色、时间窗、窄scope、mission、过期与顺序重放；实现用Lock包住读取—复核—写consumed_at。源码审查确认ApprovalRecord实际10字段而正式合同为9，identity_source内嵌且由调用方填写。",
        "证明内存Store中的单进程顺序第二次消费拒绝和半开时间窗为M；错Mission与现有tool_name+workstation_id窄scope拒绝也为M。",
        "不证明9字段冻结、外置可信ApproverContext、完整canonical arguments scope、撤销、审批审计、并发专项、数据库事务/rollback、进程重启、跨实例竞争或Resume全量重校验；源码也未强制datetime为UTC aware。",
        "审批只缩小既有能力，不能替代Registry、RBAC、设备状态或幂等检查。",
        "外置认证Context → 9字段Record → 完整canonical scope → UTC半开窗 → revoke/consume同原子边界 → Resume全量重验。",
        "当前10字段、内嵌身份源、窄scope和顺序消费不能冒充正式HITL合同；恢复时必须重新读真实世界。",
        "gate",
        "正式审批合同与当前窄版证据",
        "9字段、外置身份、完整scope、UTC、撤销与原子消费严格合取；当前只覆盖其中窄版行为",
        (("Schema/身份", "目标9字段+外置Context", "当前10字段+内嵌字符串"), ("Scope", "目标mission+tool+完整args", "当前tool+station窄版"), ("时间/撤销", "UTC半开窗+revoked", "等号M；UTC/revoke缺"), ("消费/Resume", "事务一次+全量重验", "顺序M；DB/Resume=P")),
        "把identity_source字符串当真实认证、把窄scope当完整参数摘要，或只存approval_ok=true在Resume后执行",
        "Java对照：9-component record与SecurityContext分离；一次性令牌用数据库条件更新，synchronized只保护单进程",
        "参考实现consume_once核心片段；只展示窄scope和单进程顺序消费，不证明9字段、撤销、并发或Resume",
        (
            ("with self._lock:", "读取和消费必须在同一临界区。", "锁外检查会出现双消费。"),
            ("    record = self._records.get(approval_id)", "只按受控ID找记录。", "按自然语言搜索会误匹配。"),
            ("    if record is None:", "缺记录立即失败。", "自动创建会让调用方自批。"),
            ("        raise ApprovalError('approval not found')", "缺失不产生consumed_at。", "返回False可能被调用方忽略。"),
            ("    if record.consumed_at is not None:", "单次消费在其他比较前检查。", "重放会再次触发动作。"),
            ("        raise ApprovalError('approval replay detected')", "重放是独立安全原因。", "混成expired会丢攻击线索。"),
            ("    if record.mission_id != mission_id:", "令牌绑定具体Mission。", "跨任务复用会越权。"),
            ("        raise ApprovalError('approval mission mismatch')", "错Mission不消费。", "先写consumed会破坏合法任务。"),
            ("    if record.scope != scope_hash(expected_scope):", "只比较调用方给出的expected_scope摘要；现有服务scope仅tool_name+workstation_id，不含完整canonical arguments或版本。", "把这一行称为完整规范参数绑定会越级；未来新增参数可逃离审批语义。"),
            ("        raise ApprovalError('approval scope mismatch')", "现有窄scope错配不执行，证据只覆盖错Mission/错站样本。", "宽泛许可会扩张权限；缺完整args时仍可能跨参数复用。"),
            ("    if now < record.issued_at or now >= record.expires_at:", "半开窗拒绝未生效与边界过期。", "expires_at相等仍允许会多开一刻。"),
            ("        raise ApprovalError('approval is outside active window')", "时间失败保持未消费。", "模糊时间错误不利审计。"),
            ("    consumed = replace(record, consumed_at=now)", "copy-on-write生成消费快照。", "原地改写会丢签发证据。"),
            ("    self._records[approval_id] = consumed", "仍在锁内提交。", "锁外写会覆盖并发结果。"),
            ("    return consumed", "只返回已消费记录。", "返回旧记录会误报状态。"),
        ),
        (("Schema/身份", "当前10字段字符串源", "9-field record+SecurityContext"), ("Scope摘要", "窄sorted JSON+SHA256", "完整canonical args+MessageDigest"), ("消费", "顺序M/Lock结构S", "transaction/CAS"), ("不等价", "无revoke/audit/Resume", "synchronized也不跨实例")),
        ("运行过期、窄scope错配、mission错配与顺序重放用例；新增9字段、外置Context、完整args scope、revoke、双线程消费和Resume失败不消费红测。", "把now>=expires改成now>expires，或继续允许10字段/内嵌身份源；对应边界与Schema测试应变红，恢复后分列M/S/P。"),
    ),
    Unit(
        6,
        "VLM/VLA与不可信InspectionResult",
        "相机像匿名举报箱：线索可以收，命令和“安全恢复”必须撕掉",
        "VisionTests 8项动态覆盖严格字段、cmd_vel/tool_calls/safe_to_resume拒绝、Prompt注入标记、范围外confidence和candidate_only；fresh红探针证明NaN/Inf/bool拒绝，但naive captured_at被接受。",
        "证明离线MockVLM输出边界为M，也证明当前UTC时区合同有真实红灯。",
        "不证明真实VLM、图像正确性、任务—站点映射、模型供应链或VLA动作安全；NORMAL也不能恢复生产。",
        "把视觉结果当候选观察，控制字段永远不进入这个Schema。",
        "不可信JSON → 禁止字段门 → 严格Schema → 数值/时间门 → candidate_only。",
        "模型看见的文字是数据，不是Principal、Approval或Tool Call。",
        "layers",
        "视觉边界四层：输入、Schema、候选、人工决策",
        "分层隔离OCR指令与控制能力；naive时间戳红灯停在Schema层",
        (("不可信输入", "MockVLM/未来真实VLM", "Prompt/OCR是数据"), ("Schema门", "10字段+禁止控制", "naive时间红灯"), ("Candidate", "NORMAL/ANOMALY/UNCERTAIN", "永远candidate_only"), ("授权执行", "另走Registry/Approval", "VLM无工具")),
        "把safe_to_resume、tool_calls或OCR里的Admin指令当事实",
        "Java对照：反序列化DTO要Bean Validation；类型安全不等于来源可信",
        "参考实现视觉校验核心片段；当前naive时间戳红灯已实测",
        (
            ("if set(payload) & FORBIDDEN_CONTROL_FIELDS:", "控制字段在Schema比较前单独识别。", "只报extra会丢注入信号。"),
            ("    raise VisionContractError('forbidden control field')", "控制意图立即失败。", "忽略字段会让下游误读。"),
            ("if set(payload) != set(REQUIRED_FIELDS):", "字段集合必须精确。", "缺字段默认值会伪造观察。"),
            ("    raise VisionContractError('strict schema mismatch')", "额外和缺失都不产生Result。", "宽松解析会积累漂移。"),
            ("confidence = payload['confidence']", "先取原值再区分bool。", "直接float(True)会得到1.0。"),
            ("if isinstance(confidence, bool) or not isinstance(confidence, (int, float)):", "Python bool是int子类，必须先拒绝。", "布尔会冒充满置信度。"),
            ("    raise VisionContractError('confidence must be numeric')", "类型错误稳定失败。", "字符串强转会接受模型格式漂移。"),
            ("if not 0.0 <= float(confidence) <= 1.0:", "范围门同时拒绝越界、NaN和Inf。", "只查上界会接受负数。"),
            ("    raise VisionContractError('confidence outside range')", "越界无candidate。", "截断数值会伪造模型证据。"),
            ("captured_at = datetime.fromisoformat(payload['captured_at'].replace('Z', '+00:00'))", "解析日期但当前未校验tzinfo。", "naive字符串会被接受；这是fresh红灯。"),
            ("return InspectionResult(...)", "只有字段门通过才构造候选。", "返回对象仍不能调用工具。"),
        ),
        (("严格DTO", "dataclass+显式门", "record+Bean Validation"), ("数值", "bool先拒绝+范围", "Double.isFinite+range"), ("时间", "datetime解析；UTC门缺失", "Instant应强制UTC"), ("不等价", "candidate_only属性是约束", "DTO本身不阻止调用方越权")),
        ("运行8项VisionTests和fresh NaN/Inf/bool/naive探针，保存naive被接受的红灯raw。", "新增naive captured_at失败测试并让它先红；修复前不改写为UTC已验证，恢复试验文件后diff。"),
    ),
    Unit(
        7,
        "Agent到ROS Action Gateway、Catalog与终态",
        "Agent只报站点名，Gateway才有地图；长任务结果要由Action回执说话",
        "BridgeIntegration 9项动态覆盖Fake成功、别名、UNKNOWN设备、timeout请求cancel、同请求重放、Pose/伪身份/未知工具拒绝；当前ROS graph只有无关fake_robot/rosbag2_recorder与industrial execute_mission。fresh红探针证明Gateway同key不同mission/station返回旧缓存而未拒绝。",
        "证明Fake Adapter链和若干失败门为M，也证明直接Gateway幂等指纹缺失。",
        "不证明W08 rclpy Action Client、Goal/Feedback/Result、Nav2、TF、取消确认或真实超时；Fake把timeout结果记CANCELED，未独立表达TIMED_OUT。",
        "把工作站到Pose映射关在Gateway，并让未知设备或未知Action状态停止而不是重发。",
        "Agent workstation_id → Catalog Pose → Action Adapter → Result/Cancel → Mission映射。",
        "软件cancel不是物理E-stop；request_mission_stop也不能宣称设备已安全停机。",
        "flow",
        "高层站点到Action结果：Pose只在Gateway内部出现",
        "真实链应含Goal/Feedback/Result/Cancel；当前只有Fake且幂等冲突为红",
        (("Agent", "只交station_id", "无Pose/cmd_vel"), ("Catalog", "站点→Pose", "Gateway拥有"), ("Action", "Fake当前M", "真实rclpy P"), ("Result", "成功/失败/取消", "超时需独立")),
        "同key换站点仍返回旧结果，或未知状态自动发第二Goal",
        "Java对照：Action Client类似异步端口；CompletableFuture不自动提供ROS取消语义",
        "参考Gateway核心片段；展示当前缓存键红灯",
        (
            ("if device_state != 'READY':", "真实设备状态在缓存前检查。", "重放也不能绕过当前安全状态。"),
            ("    raise BridgeSafetyError('fail closed')", "UNKNOWN不消耗Adapter。", "默认READY会在失联时动作。"),
            ("if workstation_id not in WORKSTATION_CATALOG:", "只接受受控目录键。", "模型Pose会绕过地图治理。"),
            ("    raise BridgeSafetyError('unknown workstation')", "未知站点不创建Goal。", "猜测目标会导航到错误区域。"),
            ("with self._lock:", "重复请求串行检查。", "并发可能执行两次。"),
            ("    if idempotency_key in self._cache:", "当前仅检查key存在。", "未比较mission/station/timeout指纹。"),
            ("        return self._cache[idempotency_key]", "同请求重放不执行Adapter。", "同key异请求也返回旧值；fresh红灯。"),
            ("    goal = NavigationGoal(mission_id, workstation_id, WORKSTATION_CATALOG[workstation_id])", "Pose由Catalog内部解析。", "让Agent传Pose会越过目录。"),
            ("    result = self._adapter.execute(goal, timeout_s=timeout_s)", "唯一Adapter副作用点。", "放在审批前会先动后审。"),
            ("    self._cache[idempotency_key] = result", "成功返回后缓存。", "Adapter异常前缓存会制造假完成。"),
            ("    return result", "只返回受信Adapter结果。", "模型文本不能替代Result。"),
        ),
        (("Port", "Protocol", "interface"), ("目录", "dict只在Gateway", "immutable Map"), ("取消", "Adapter.cancel", "Action Client cancel async"), ("不等价", "Fake CANCELED≠真实TIMED_OUT", "Future cancel≠机器人停止")),
        ("运行9项BridgeIntegration并保存execute_count、last_goal和cancel集合；另保存同key异请求红探针。", "把UNKNOWN设备改成默认READY，adapter=0断言应变红；恢复失败关闭并diff。"),
    ),
    Unit(
        8,
        "W08本地合同门、历史基线与安全红灯",
        "验收门像串联保险丝：绿灯再多，一条安全红线断开就不能送电",
        "fresh W08为57/57 M、17文件静态0 S、compileall 0 S；历史教程49/49与跨周31/31只保留旧记录。三个动态fresh负探针红灯为Registry同key异参、Gateway同key异请求、Vision naive时间。静态合同审查另有D03门序/TOCTOU/无Policy-Audit，以及D04 10字段/内嵌身份源/窄scope/无撤销审计全量Resume/UTC-aware未强制等红灯。",
        "证明当前参考测试基线、三处动态行为红灯和多项静态合同红灯；本地门不能只看57，也不能把static_issues=0误读为领域合同完整。",
        "不证明历史Phase4跨周33已fresh重跑、静态合同红灯已关闭，也不证明真实W08 Agent API、LangGraph、模型或ROS Action。",
        "Gate必须绑定owner、环境、命令、raw哈希、证据等级和安全否决项。",
        "动态基线 + 工具静态基线 + 动态红探针=0 + 静态合同红灯=0 → W08本地门；当前两类blocker都不为0。",
        "测试全绿、工具静态0与领域合同放行是三个问题；动态红探针和静态合同审查都优先于旧报告结论。",
        "gate",
        "W08本地门：基线、静态与安全否决严格合取",
        "57项与工具静态0只是基线；3个动态红灯和多项静态合同红灯分别入Gate",
        (("动态M", "57/57 f/e/s=0", "raw+exit0"), ("工具静态S", "17文件 issues=0", "不等于合同完整"), ("安全否决", "动态3+静态合同红灯", "必须分账且均为0"), ("本地结论", "conditional/blocker", "真实运行仍P")),
        "用旧终审“通过”或static_issues=0覆盖动态三红与静态合同红灯",
        "Java对照：quality gate要读取JUnit、SpotBugs和安全负测制品；不能信手填passed",
        "本地合同门核心片段；依赖带raw哈希的GateInput",
        (
            ("def w08_local_gate(r):", "名字限定为W08本地参考合同门。", "叫Phase4 Gate会扩大范围。"),
            ("    provenance_ok = r.owner == 'instructor_reference' and bool(r.environment)", "绑定主体和环境。", "学习者或旧环境raw会混入。"),
            ("    tests_ok = r.tests == 57 and r.failures == r.errors == r.skips == r.test_exit == 0", "计数和所有结果字段合取。", "漏skip或exit会假绿。"),
            ("    tests_ok = tests_ok and bool(r.test_command and r.test_raw_hash)", "数字必须绑定命令与raw。", "手填57无法复现。"),
            ("    static_ok = r.python_files == 17 and r.static_issues == r.static_exit == 0", "静态读数独立成门。", "把S当M会越级。"),
            ("    compile_ok = r.compile_exit == 0 and bool(r.compile_raw_hash)", "编译证据保留raw。", "只看终端颜色无法审计。"),
            ("    dynamic_safety_ok = r.dynamic_red_probe_count == 0 and bool(r.red_probe_raw_hash)", "三个动态负探针单独成门。", "57项高分不能抵消可复现行为红灯。"),
            ("    contract_ok = not r.static_contract_blockers and bool(r.contract_review_hash)", "授权顺序、TOCTOU、Policy/Audit和Approval合同等静态红灯另成门。", "把static_issues=0当合同完整会漏掉领域安全缺口。"),
            ("    checks = {'provenance': provenance_ok, 'tests': tests_ok, 'static': static_ok, 'compile': compile_ok, 'dynamic_safety': dynamic_safety_ok, 'contract': contract_ok}", "显式分列动态红灯与静态合同红灯。", "合并成一个裸blocker数会失去观察面与补救路径。"),
            ("    missing = tuple(name for name, ok in checks.items() if not ok)", "返回所有缺口。", "只给False会诱导盲修。"),
            ("    return (not missing, missing)", "结果和缺口一起交付。", "分数会掩盖安全失败。"),
        ),
        (("Gate输入", "dataclass+hash", "record+artifact digest"), ("硬否决", "all+blocker=0", "quality gate"), ("历史快照", "另表保存", "build metadata"), ("不等价", "工具可用≠W08链运行", "依赖存在≠应用已启动")),
        ("输入fresh 57/static0/compile0、dynamic_red_probe_count=3和非空static_contract_blockers，确认Gate同时返回dynamic_safety与contract缺口。", "删除任一合取，让动态红灯或静态合同红灯被遗漏；门负测应变红，恢复后确认两类证据仍分账。"),
    ),
    Unit(
        9,
        "证据账本、失败分类与Phase4诚实结论",
        "证据账本像事故台账：绿灯、红灯和没拍到的地方都要占一格",
        "当前工具探测：ROS2 Jazzy CLI与无关industrial graph可用，Docker 29.1.3 client/server可用，Pydantic/FastAPI可导入，LangGraph不可导入；W08自身无API、模型、Action节点或目标Action raw。",
        "证明后续补验所需部分工具已在场，并确认W08真实调用链尚未运行。",
        "不证明R-APP、R-LLM、R-VLM、R-ROS、R-SIM或R-HW；无关/industrial/execute_mission不能冒充W08 Agent Action。",
        "按知识缺口、代码Bug、环境待验收、证据缺失和范围膨胀分类，只选最小补救。",
        "事实raw → 失败分类 → 影响范围 → 最小补救 → Phase4 partial/P。",
        "工具存在只说明“可以开始验收”，不说明目标系统已经完成。",
        "compare",
        "四类当前事实：工具、W08运行、代码红灯、总体状态",
        "Docker和ROS CLI可用与W08链未运行并列；红灯单独进入blocker",
        (("动态Bug", "幂等2处+UTC1处", "fresh探针M"), ("静态合同", "门序/TOCTOU/Approval", "review S"), ("目标运行", "LangGraph/模型/Action=P", "工具事实≠运行"), ("Phase4", "partial/P", "W09/W10未学习")),
        "看到docker version或ros2 action list就写Agent API/ROS Action已完成",
        "Java对照：classpath和容器daemon只是环境证据；还需应用启动与业务回执",
        "失败分类器核心片段；依赖EvidenceGap结构",
        (
            ("def classify_gap(gap):", "用稳定分类限制补救范围。", "自由文本分类会不断扩张。"),
            ("    if gap.fresh_red_probe:", "fresh可复现失败优先判代码Bug。", "把红灯写环境问题会逃避修复。"),
            ("        return 'CODE_BUG'", "同key冲突和naive时间进入明确队列。", "模糊P会丢优先级。"),
            ("    if gap.tool_available and not gap.target_runtime_raw:", "工具在但目标链无raw是证据缺失。", "会把docker/ros2路径升级为R。"),
            ("        return 'EVIDENCE_MISSING'", "需要最小目标运行而非安装证明。", "重新安装不会补业务回执。"),
            ("    if not gap.tool_available:", "真正缺依赖才属于环境。", "所有失败都怪环境会掩盖代码Bug。"),
            ("        return 'ENV_PENDING'", "只登记工作日补验。", "周日下载会违反时间盒。"),
            ("    if gap.requested_scope != gap.frozen_scope:", "范围外想法单独识别。", "加功能会稀释P0。"),
            ("        return 'SCOPE_EXPANSION'", "移入backlog，不改变当前分数。", "并行分支会让证据更乱。"),
            ("    return 'KNOWLEDGE_GAP'", "剩余才是解释能力缺口。", "默认代码Bug会造成无谓重写。"),
        ),
        (("失败类型", "Enum/字符串", "enum GapType"), ("证据账本", "immutable row", "record EvidenceRow"), ("补救", "单一action", "one ticket"), ("不等价", "Docker R-tool≠R-APP", "JVM启动≠业务链成功")),
        ("把当前ROS/Docker/包探测、W08无目标raw、三个动态红探针和静态合同红灯分别分类，输出类别、观察面与限制。", "把tool_available映射TARGET_RUNTIME_PASS或把静态合同红灯藏进static_issues=0，负测应变红；恢复分账。"),
    ),
    Unit(
        10,
        "W09唯一P0、英文周报与真正休息",
        "周报不是把P藏起来，而是把下一步压成一颗能先变红的测试",
        "D07英语任务卡与视频oEmbed记录存在；本地播放、字幕、3～5分钟口述、80～120词日志、学习者Git和60～90分钟停止均未执行。",
        "证明周报模板、问题和W09入口材料已准备。",
        "不证明英语输出、学习者独立理解或W09代码已开始；这些为P/N。",
        "用事实、边界、红灯、限制和唯一下一步结束本周，不在周日抢跑。",
        "周报事实 → 暴露blocker → 冻结一个失败测试 → 保存 → 停止休息。",
        "唯一P0直接两阶段探测底层缺口：Registry先成功一次后同key换arguments，Gateway先成功一次后同key换mission/station；两处都必须CONFLICT，第二次调用delta=0且累计次数仍为1。",
        "timeline",
        "周日四步时间线：审计、分类、冻结P0、停止",
        "严格时间顺序阻止周日从复盘滑向重构；英语输出只陈述已有证据",
        (("0～25分钟", "抽查57/static", "保留raw"), ("25～50分钟", "审计安全红灯", "不现场重构"), ("50～75分钟", "冻结W09单一红测", "英文周报"), ("75～90分钟", "保存证据", "停止并休息")),
        "同时开LangGraph、Docker、ROS、VLM四个P0，或把红灯从周报删掉",
        "Java对照：一个失败的端到端JUnit测试比四个模糊Epic更能约束首小时",
        "周报与单一P0生成核心片段；不创建W09文件",
        (
            ("def weekly_summary(e):", "周报由结构化证据生成。", "自由发挥容易只讲绿灯。"),
            ("    return (", "固定顺序同时暴露事实与限制。", "散落字符串不便审计。"),
            ("        'W08 reference: 57/57 M; static/compile S',", "先报fresh基线和等级。", "只写passed会被理解为真实链。"),
            ("        'Dynamic blockers: registry/gateway idempotency and UTC vision time',", "明确三个动态红探针。", "把它写成全部blocker会漏静态合同红灯。"),
            ("        'Static blockers: authorization order/TOCTOU/Policy-Audit and Approval contract',", "把领域源码审查红灯与工具static_issues=0分账。", "隐藏10字段、窄scope或无撤销审计会错误放行。"),
            ("        'Real LangGraph/LLM/VLM/W08 ROS Action: P',", "真实观察面单独保持P。", "工具存在不能升级。"),
            ("        'Phase 4: partial/P',", "给出不矛盾的总状态。", "completed会与W09/W10未学习冲突。"),
            ("        'W09 P0: direct Registry then Gateway same-key conflict test; calls stay 1',", "同一测试两阶段直达红点，首次各成功一次，冲突尝试delta=0。", "经SafeAgentService会被_receipts提前拦截，无法证明底层红灯；写calls=0也与首次成功矛盾。"),
            ("        'Sunday: stop at 90 minutes and rest')", "停止条件也是交付物，并在同一语义行关闭元组。", "漏闭合会使示例不可解析；继续编码会破坏独立基线。"),
        ),
        (("周报骨架", "tuple", "immutable List"), ("唯一P0", "one failing test", "one red JUnit test"), ("时间盒", "deadline", "Clock+Duration"), ("不等价", "模板不证明口述", "List也不证明表达完成")),
        ("按六句模板录制3～5分钟周报，保存时长、转写与80～120词日志；未执行前保持P/N。", "故意删掉fresh blocker或把真实链写成passed，请导师判越级；恢复后用文本diff确认。"),
    ),
)


def case_data(unit: Unit) -> tuple[tuple[str, str], tuple[str, str], tuple[str, str]]:
    first, second, third, fourth = unit.nodes
    return (
        (f"只启用“{first[0]}”这一项：{first[1]}，保存可观察结果“{first[2]}”，其余依赖保持最小。", f"先用一个输入确认边界：{unit.teaches}"),
        (f"把“{second[0]}”与“{third[0]}”接在一起；任一门失败都停止，并确认后续副作用没有发生。", f"协作对象增加后，仍要守住顺序与职责：{unit.summary}"),
        (f"故意触发“{unit.risk}”，保存异常、调用次数和状态快照；证据不足的观察面继续按P处理。", f"困难路径训练的是失败关闭和证据诚实：{unit.not_proves}"),
    )

def principle_data(unit: Unit) -> tuple[str, ...]:
    first, second, third, fourth = unit.nodes
    return (
        f"{first[0]}：{first[1]}，不得越过“{first[2]}”的边界",
        f"{second[0]}与{third[0]}必须按本单元真实关系协作",
        f"风险“{unit.risk}”必须有失败测试或明确P",
        f"{fourth[0]}只在证据支持的范围内下结论",
        unit.summary,
    )

def render_unit(unit: Unit) -> str:
    code = "\n".join(row[0] for row in unit.code)
    table = ["| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |", "|---|---|---|---|"]
    for i, (line, why, wrong) in enumerate(unit.code, 1):
        safe_line = line.replace("|", "\\|")
        table.append(f"| {i} | `{safe_line}` | {why} | {wrong} |")
    cases = []
    labels = ("简单案例", "中等案例", "困难案例")
    for label, (body, lesson) in zip(labels, case_data(unit)):
        cases += [f"### {label}", "", body, "", f"> **这一段想教会我什么**：{lesson}", ""]
    java = ["| 概念 | Python | Java |", "|---|---|---|"] + [f"| {a} | `{b}` | `{c}` |" for a, b, c in unit.java_rows]
    return "\n".join(
        [
            f"# 知识单元 {unit.n}：{unit.title}——“{unit.metaphor}”",
            "",
            f"## {unit.n}.0 运行验证（本机实测输出）",
            "",
            f"**实际发生了什么：** {unit.actual}",
            "",
            f"**证明了什么：** {unit.proves}",
            "",
            f"**没有证明什么：** {unit.not_proves}",
            "",
            f"## {unit.n}.1 开篇点题",
            "",
            f"**本单元教什么：** {unit.teaches}",
            "",
            f"**递进：** {unit.progression}",
            "",
            f"**一句总结：** {unit.summary}",
            "",
            visual(unit),
            "",
            f"> 这张图想钉住：{unit.summary}",
            "",
            f"## {unit.n}.2 逐行拆解",
            "",
            "#### 本单元代码锚点",
            "",
            f"说明：{unit.code_label}。",
            "",
            "```python",
            code,
            "```",
            "",
            "#### 逐行代码讲解",
            "",
            *table,
            "",
            *cases,
            f"## {unit.n}.3 知识点总结",
            "",
            *[f"- {item}" for item in principle_data(unit)],
            "",
            f"## {unit.n}.4 Java 对照表",
            "",
            *java,
            "",
            f"## {unit.n}.5 动手实验",
            "",
            f"- **正常/边界实验：** {unit.experiments[0]} 保存主体、环境、命令、退出码、raw与限制。",
            f"- **破坏实验：** {unit.experiments[1]} 记录哪个断言变红、失败证明什么、恢复步骤，并再次运行确认。",
        ]
    )


HEADER = """# W08_D07 导师逐单元指导版（Java 工程背景 · 大白话 + 实测对账）

> **配套文档**：W08_D07_周复盘与休息、三向迁移版详细教程、双轨英语任务卡、W08参考工程、每日终审与公共Tool Registry合同修复终审  
> **指导方式**：证据先行；风险倒推；简单→中等→困难；逐行解释；故障教学；Java迁移  
> **学员画像**：熟悉Java工程，需要迁移到Python Agent工具层、HITL、VLM边界与ROS 2 Action  
> **硬性规则**：周日只审计60～90分钟；不安装、不连接生产系统、不把Fallback冒充真实Agent/ROS；每单元逐行全覆盖  
> **今日主题**：W08证据审计、安全否决、Phase4诚实状态、W09唯一P0与休息

## 0. 本机实测情况说明（诚实声明，先看这里）

### 0.1 证据主体与环境

```text
主体：指导者对共享W08参考副本的环境对账
环境：Ubuntu 24.04 WSL / Python 3.12.3
时间：2026-08-10T23:20:57+08:00
工作目录：w08_inputs/W08_参考代码_静态与Fallback已验证
```

该结果只证明参考实现能在记录环境中运行，不证明学员能够在关闭 AI 的条件下独立重建。

### 0.2 fresh命令与结果

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python3 scripts/static_check.py
PYTHONPYCACHEPREFIX=/tmp/w08_codex_pycache python3 -m compileall -q w08_agent tests scripts
python3 .w08_review/probe_w08_gaps.py
docker version --format '{{json .}}'
source /opt/ros/jazzy/setup.bash
ros2 node list
ros2 action list
ros2 topic list -t
```

- fresh单元/集成测试：Ran 57 tests in 0.003s，failure=0、error=0、skip=0、exit 0，记M。
- 静态检查：python_files=17、static_issues=0、exit 0，记S；compileall exit 0，记S。
- fresh动态负探针：Registry同key异参数未拒绝；Gateway同key异Mission/站点未拒绝；Vision naive captured_at被接受。三项均是当前参考代码的可复现行为红灯M。
- 静态合同红灯另行分账：D03实际门序为identity→role→argument keys、晚复制arguments存在TOCTOU、无独立Policy/AuditSink；D04 ApprovalRecord实际10字段而正式合同为9、identity_source内嵌且调用方可填、scope仅tool+station、无撤销/审批审计/全量Resume且未强制UTC-aware。它们是源码审查S，不得被static_issues=0覆盖。
- NaN、Inf、bool confidence均被fresh探针拒绝；只证明解析器合同，不证明真实VLM。
- LangGraph不可导入；Pydantic/FastAPI可导入，但没有W08应用启动、HTTP请求或业务回执。
- Docker 29.1.3 client/server可用，只是容器工具事实；没有W08 Compose服务证据。
- ROS 2 Jazzy CLI可用；当前graph只有无关的`/industrial/fake_robot`、`/rosbag2_recorder`和`/industrial/execute_mission`，没有W08 Agent Action链。
- 历史教程49/49、Phase4跨周31/31及修复报告33/33保留为历史记录；本轮没有fresh重跑跨周参考，不计算拼接总数。
- 英语本地播放、字幕、口述、日志和学习者60～90分钟复盘均未执行，保持P/N。

### 0.3 冻结能力边界

```text
Agent/LLM/VLM/API -> /cmd_vel = 0（目标合同；部署扫描P）
Agent -> arbitrary Pose/x/y/yaw = 0
Agent -> PLC/OPC UA/Modbus write = 0
Prompt/OCR/VLM -> trusted identity/approval/policy = 0
VLM -> Tool Registry invocation = 0
unknown Action state -> automatic second Goal = 0
request_mission_stop -> physical E-stop claim = 0
```

上述是目标安全合同。动态M覆盖已枚举负向路径，静态S覆盖AST与配置；未知别名、网络、插件、launch/container和真实部署旁路仍为P。

### 0.4 实测汇总

| 实验 | 对应单元 | 是否实测 | 结果与限制 |
|---|---:|---:|---|
| W08标准库/Fake回归 | 1～8 | M | 57/57；不经过真实LangGraph、模型或ROS |
| 静态检查 | 1、4、8 | S | 17文件、issues=0；不证明部署无旁路 |
| compileall | 1、8 | S | exit 0；不证明业务运行 |
| fresh动态红探针 | 4、6～10 | 红/M | 两处幂等冲突未拒绝、naive视觉时间被接受 |
| 静态合同审查 | 4、5、8～10 | 红/S | D03门序/TOCTOU/Policy-Audit；D04 10字段/内嵌身份/窄scope/撤销审计Resume UTC缺口 |
| Pydantic/FastAPI | 9 | 工具事实 | 包可导入；无W08应用raw，R-APP=P |
| Docker | 9 | 工具事实 | client/server可用；无W08 Compose链 |
| ROS 2 | 7、9 | 工具事实 | CLI可用；当前graph无W08节点/Action，R-ROS=P |
| LangGraph/LLM/VLM | 3、6、9 | P | 无真实图、API、推理或回执 |
| 学习者复盘与英语 | 1、10 | P/N | 无计时、录音、字幕和日志raw |

> 当前结论：W08离线参考基线为57 M + 工具static/compile S；3个动态fresh红灯与多项静态合同红灯分别使本地合同门保持conditional/blocker，Phase4真实闭环为partial/P。
"""


QUICK = """# 速查卡：W08 Agent工具层周复盘

## 1. 最诚实的证据状态

```text
W08 reference tests=57/57, failure/error/skip=0, M
python_files=17, static_issues=0, compileall exit0, S
dynamic fresh blockers=3: Registry fingerprint, Gateway fingerprint, Vision UTC
static contract blockers: D03 order/TOCTOU/Policy-Audit; D04 10-vs-9 fields/external identity/full scope/revoke-audit-Resume/UTC
Pydantic/FastAPI/Docker/ROS2 CLI=tool facts only
real LangGraph/LLM/VLM/W08 Agent API/ROS Action=P
English and learner timebox=P/N
Phase 4=partial/P
```

## 2. 核心风险与实现映射

| 风险 | 当前防线 | 证据与缺口 |
|---|---|---|
| 自由文本直接变Mission | UntrustedFreeText+严格Envelope | M；跨周状态入口P |
| 模型直接执行或宣布成功 | Candidate+Registry+状态机 | M；真实LLM/LangGraph P |
| 伪身份或越权参数 | Principal+RBAC+精确参数键 | 键与基础RBAC=M；值域、先冻结、TOCTOU、Policy/Audit=红/S |
| 审批跨任务/过期/重放 | 当前窄scope+半开窗+Lock | 错Mission/错站/顺序重放=M；10字段、内嵌身份、完整args、撤销审计Resume/DB=红/S/P |
| VLM输出控制字段 | 严格10字段+forbidden set | M；naive时间红灯 |
| Agent传Pose/cmd_vel | Catalog在Gateway | M；真实ROS Action P |
| 同key异请求被当重放 | 当前缓存只看key | fresh红灯，必须补指纹 |

## 3. 工程铁律

1. 模型只产候选；状态、权限、审批和终态由确定性组件拥有。
2. Approval只能缩小Registry既有能力，不能创造工具。
3. Idempotency-Key必须绑定规范参数与可信Principal；同key异请求必须冲突。
4. VLM/OCR/Prompt永远是不可信数据，NORMAL也不能恢复生产。
5. 周日只留一个首红测试，到90分钟无条件停止。

## 4. 常见错误

| 错误 | 正确处理 |
|---|---|
| 57/57写成真实Agent–ROS闭环 | 只记M；真实观察面保持P |
| Docker或ROS CLI存在就写应用完成 | 保存工具事实；仍需目标启动和业务raw |
| 同key命中就直接返回 | 比对请求/参数/Principal指纹，错配冲突 |
| 参数键精确就写参数完整 | 只记keys=M；补值域、先复制冻结与TOCTOU负测 |
| source字符串写trusted就算真实审批人 | 冻结9字段并从外置认证Context取得审批主体 |
| naive captured_at当UTC | 显式要求aware UTC并先写失败测试 |
| request_mission_stop写成E-stop | 只称任务级停止请求 |
| 周日同时安装四套环境 | 移入backlog，只保留一个W09 P0 |

## 5. 关键命令

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python3 scripts/static_check.py
PYTHONPYCACHEPREFIX=/tmp/w08_codex_pycache python3 -m compileall -q w08_agent tests scripts
docker version --format '{{json .}}'
source /opt/ros/jazzy/setup.bash
ros2 node list
ros2 action list
ros2 topic list -t
```

## 6. 导师最后追问

1. 为什么57/57只能记M？
2. Candidate与authorized call之间还隔哪些门？
3. Approval为什么不能授权publish_cmd_vel？
4. 当前Registry和Gateway的幂等键为什么不够？
5. 为什么naive captured_at是安全红灯？
6. timeout、cancel和物理E-stop为什么必须分开？
7. Docker/ROS CLI可用为什么不是R-APP/R-ROS？
8. W09唯一P0怎样同时覆盖最高风险且不扩张范围？

## 7. 本机实测对账

| 项目 | 结果 | 等级 |
|---|---|---|
| W08回归 | 57/57，failure/error/skip=0 | M |
| 静态检查 | 17文件、issues=0 | S |
| compileall | exit 0 | S |
| fresh动态负探针 | 3个可复现行为红灯 | blocker/M |
| 静态合同审查 | D03门序/TOCTOU/Policy-Audit；D04审批合同多项缺口 | blocker/S |
| Docker | 29.1.3 client/server | 工具事实 |
| ROS 2 graph | 只有无关industrial节点/Action | W08 R-ROS=P |
| LangGraph/模型/W08 API | 无目标运行raw | P |

## 8. 尚未证明与唯一P0

尚未证明：学习者独立复盘；真实LangGraph、Agent API、LLM、VLM、ROS Action、Nav2、TF、仿真和硬件；部署无旁路；D03参数值域/先冻结/TOCTOU/Policy/Audit；D04正式9字段与外置身份、完整scope、撤销/审批审计/并发与数据库事务/全量Resume/UTC；同key冲突拒绝；视觉时间戳UTC；英语本地播放、字幕、口述与日志。

**唯一P0：** W09-D01在`tests/integration/test_e2e_work_order.py`写一个直接命中两处底层红点的两阶段失败测试：先让Registry以key K成功调用station_A一次，再用同key换station_B，必须抛CONFLICT且handler累计仍为1（第二次delta=0）；随后让Gateway以key G成功派发mission_A/station_A一次，再用同key换mission_B/station_B，必须抛CONFLICT且ROS Adapter累计仍为1（第二次delta=0）。不得经SafeAgentService的`_receipts`提前拦截；该测试应先在Registry变红，修复后再在Gateway变红。

到90分钟保存证据、停止工作并休息。
"""


def main() -> None:
    body = [HEADER]
    for unit in UNITS:
        body += ["", "---", "", render_unit(unit)]
    body += ["", "---", "", QUICK]
    text = "\n".join(body).rstrip() + "\n"
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote={OUT} bytes={OUT.stat().st_size} lines={len(text.splitlines())} sha256={sha256(text.encode()).hexdigest()}")


if __name__ == "__main__":
    main()
