from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path


OUT = Path(
    "/mnt/c/Users/Administrator/.codex/visualizations/2026/08/10/"
    "019fea36-8d46-7153-a742-904d87b73cd1/W09_D07_agent_draft.md"
)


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
    kind: str
    svg_title: str
    svg_desc: str
    nodes: tuple[tuple[str, str, str], ...]
    risk: str
    code_label: str
    code: tuple[tuple[str, str, str], ...]
    java_rows: tuple[tuple[str, str, str], ...]
    cases: tuple[tuple[str, str], tuple[str, str], tuple[str, str]]
    experiments: tuple[str, str]


UNITS = (
    Unit(
        1,
        "周日时间盒与只读复盘边界",
        "复盘像飞行后的黑匣子检查：读记录，不在停机坪改发动机",
        "D07题面与英语卡已经存在；本轮指导者只运行参考回归和只读探测，没有学习者60～90分钟计时、复盘记录、口述或停止时间raw。",
        "证明周日允许动作与停止条件可以被明确列成白名单；材料准备记S。",
        "不证明学习者已开始计时、独立复盘、按90分钟停止或真正休息；这些保持P/N。",
        "把周日动作限制为读证据与记缺口，外部投递、录制、重构和W10开发一律拒绝。",
        "启动计时 → 建立只读索引 → 记录一个缺口 → 保存 → 90分钟停止。",
        "时间盒不是建议，而是本日最先执行的安全门。",
        "timeline",
        "周日只读时间线",
        "四段时间盒只产生证据索引；到点后任何动作都停止",
        (("0～15分", "读测试raw", "不改代码"), ("15～40分", "核双Gate", "缺失记P"), ("40～70分", "分类一缺口", "不扩范围"), ("70～90分", "保存并停止", "其余休息")),
        "把补投、重录或新功能伪装成复盘",
        "教学纯函数：周日动作白名单与90分钟硬停止",
        (
            ("def allowed_on_sunday(elapsed_min, action):", "把时间与动作作为显式输入。", "依赖墙钟和隐式状态会难以复核。"),
            ("    if elapsed_min < 0 or elapsed_min >= 90:", "负数和到点都默认拒绝。", "使用>90会多开一分钟。"),
            ("        return False", "停止条件先于动作类型。", "换序后到点仍可能继续。"),
            ("    allowed = {'READ_EVIDENCE', 'RECORD_GAP'}", "仅列两个只读动作。", "宽泛REVIEW会容纳外部写操作。"),
            ("    return action in allowed", "未知动作自然失败。", "默认True会放过新增动作。"),
        ),
        (("动作集合", "frozenset", "EnumSet"), ("时间上限", "整数门", "Duration"), ("默认策略", "False", "deny by default"), ("不等价", "纯函数不启动计时", "Clock也不证明已休息")),
        (("只打开test-output并记exit0。", "训练只读动作识别。"), ("README夸大ROS，只登记措辞差异。", "训练发现问题而不滑入重写。"), ("Career Gate无投递，不临时搜索或提交。", "训练外部状态缺失时守住P。")),
        ("用elapsed=0、89、90分别运行函数，确认90拒绝并保存输出。", "临时把`>= 90`改为`> 90`，确认边界测试变红；恢复后diff。"),
    ),
    Unit(
        2,
        "R、M、S、P、N证据等级与不可升级原则",
        "证据像不同接口的插头：形状不匹配，再亮也不能硬插",
        "fresh参考回归39/39、failure/error/skip=0、exit0，记M；静态8文件、unsafe=0及compileall exit0记S；Demo离线派发1次、重放true记M。真实Demo、JD、投递、ROS/Nav2/硬件无raw，保持P。",
        "证明证据类别可精确对账，且M/S不能自动升级为R-DEMO、R-JD、R-APP或R-ROS。",
        "不证明学习者本人复跑、录制、打开实时JD、提交申请或运行真实机器人链。",
        "先问声明需要哪类证据，再检查主体、环境、命令、raw和时间。",
        "声明 → 所需等级 → 证据主体/raw → 支持或拒绝。",
        "证据等级是类型系统，不是可以相互抵消的总分。",
        "mapping",
        "声明与证据类型映射",
        "Fallback、静态、Demo、JD和申请各自只接受同类证据",
        (("Fallback tested", "需要M", "39/39"), ("Static checked", "需要S", "8 files"), ("Demo recorded", "需R-DEMO", "当前P"), ("Applied", "需R-APP", "当前P")),
        "把SAMPLE、脚本或测试输出升级成真实投递",
        "证据类型映射：不同Claim不共享同一个passed",
        (
            ("REQUIRED = {", "显式声明到证据类型的映射。", "隐式排序会把M错误升级为R。"),
            ("    'fallback_tested': 'M',", "Fallback只接受M。", "用S只证明结构。"),
            ("    'demo_recorded': 'R-DEMO',", "录制需本人视频与复播。", "脚本存在不等于视频存在。"),
            ("    'job_verified': 'R-JD',", "实时JD需原始URL和双日期。", "SAMPLE不能满足。"),
            ("    'application_submitted': 'R-APP',}", "提交需私有回执，并在同一语义行关闭冻结映射。", "拆出独立右括号会让逐行覆盖计数多一行；漏闭合会使示例不可解析。"),
            ("def supports(claim, evidence):", "判断保持纯函数。", "函数内猜文件名会伪造事实。"),
            ("    return REQUIRED.get(claim) == evidence", "未知Claim自然拒绝。", "默认M会制造假绿。"),
        ),
        (("证据枚举", "Enum", "enum"), ("类型映射", "dict", "EnumMap"), ("主体绑定", "metadata", "record fields"), ("不等价", "M不是低配R", "unit pass不是deploy")),
        (("39/39支持Fallback tested。", "训练同类映射。"), ("Demo脚本已写但未录，仍为P。", "训练文件与事实分离。"), ("Tracker写SUBMITTED却无回执，不能记R-APP。", "训练外部事实必须回到本人raw。")),
        ("把当前M/S/P事实填入映射并验证五种声明。", "故意让M支持R-APP，负测应变红；恢复精确映射。"),
    ),
    Unit(
        3,
        "Technical Gate的强制项与评分",
        "Gate像串联保险丝：总分再高，一根强制保险丝断开也不能送电",
        "标准39项全绿，但fresh负探针复现：未来签发审批、空approver、额外write_plc scope、bool confidence均被接受；否定句仍派发；恰好90秒后又派发一次并最终OK。",
        "证明已有套件覆盖冻结主线；也动态证明当前套件没有关闭六类强制安全边界。",
        "不证明Approval、输入语义、置信度类型和总超时强制项完整，因此当前Technical Gate不可写PASS。",
        "评分只能展示；测试计数、Approval、幂等、超时与安全必须逐项合取。",
        "39/39 M + static S + 六项red=0 + 文档诚实 → Technical candidate。",
        "测试全绿和发布门放行是两个不同结论。",
        "gate",
        "Technical Gate强制合取",
        "39项和静态检查只是输入；六个fresh红灯使当前门保持blocked",
        (("Tests", "39/39 M", "exit0"), ("Static", "8 files S", "unsafe=0"), ("Safety", "fresh reds=6", "必须为0"), ("Verdict", "BLOCKED", "分数不抵消")),
        "用高分掩盖Approval或超时红灯",
        "本地Technical Gate：raw哈希与强制否决项",
        (
            ("def technical_gate(r):", "门读取结构化证据。", "人工勾选passed不可复现。"),
            ("    tests_ok = r.tests == 39 and r.test_exit == 0", "固定分母并检查退出码。", "只看OK字符串会误读目录。"),
            ("    static_ok = r.files == 8 and r.unsafe_paths == 0", "静态证据独立成门。", "把S写成真实运行会越级。"),
            ("    approval_ok = r.approval_reds == 0", "审批红灯为强制项。", "扣分制可能抵消越权。"),
            ("    timeout_ok = r.timeout_reds == 0", "超时重复派发必须为0。", "允许二次派发会产生重复Goal。"),
            ("    language_ok = r.language_reds == 0", "否定句派发必须关闭。", "关键词命中不等于意图同意。"),
            ("    mandatory = (tests_ok, static_ok, approval_ok, timeout_ok, language_ok)", "强制项显式列出。", "runtime_ok总开关会吞掉缺口。"),
            ("    return all(mandatory)", "任一False立即不放行。", "平均分会制造假绿。"),
        ),
        (("Gate输入", "dataclass", "record"), ("强制合取", "all", "allMatch"), ("否决项", "red count", "quality gate"), ("不等价", "39/39≠Gate PASS", "JUnit green≠release")),
        (("39/39但fresh reds=6，返回False。", "训练分数与强制项分离。"), ("总分95但timeout_reds=1，仍拒绝。", "训练物理副作用优先。"), ("旧终审写通过、fresh红探针失败，以fresh为准。", "训练证据时效与否决优先级。")),
        ("输入真实39/static/六红灯，确认返回False并列出缺口。", "删除timeout_ok合取，门负测应变红；恢复后diff。"),
    ),
    Unit(
        4,
        "Career Gate、真实JD与真实投递边界",
        "Career Gate像海关：SAMPLE护照、草稿和打开页面都不能当入境章",
        "共享材料含CV、LinkedIn、岗位矩阵、投递Tracker模板与SAMPLE；9项CareerTests全绿，但fresh探针仍让倒序双日期进入READY、让SAMPLE+SUBMITTED绕过预检进入Register并接受第6条申请。",
        "证明部分Career字段和拒绝规则可由离线测试检查，也动态证明Register和日期/数量边界仍有红灯。",
        "不证明12～20条当前JD、3～5个高匹配候选、3～5条R-APP或材料已发布；bool类型门、trusted attestation和private receipt合同也缺失，Career Gate保持partial/P。",
        "把R-JD、A队列、READY和R-APP分开计数，现实字段未知时写UNKNOWN—VERIFY。",
        "实时JD → 事实核验 → 高匹配队列 → 本人提交 → 私有回执。",
        "代码可以拒绝假记录，但不能替人研究岗位或点击提交。",
        "compare",
        "Career四层事实边界",
        "SAMPLE、实时JD、READY和SUBMITTED是四个不同事实层次",
        (("SAMPLE", "旁路红灯", "可进Register"), ("R-JD", "倒序日期红", "当前P"), ("READY", "预检不完整", "未提交"), ("R-APP", "回执合同缺失", "当前P")),
        "把模板行改成SUBMITTED或自动外投",
        "参考Career预检：代码只决定队列，不产生外部事实",
        (
            ("def career_gate(r):", "Career单独裁决。", "与Technical混为一值会掩盖P。"),
            ("    live_ok = 12 <= r.live_jds <= 20", "实时JD数量独立核对。", "SAMPLE计入会造假。"),
            ("    queue_ok = 3 <= r.high_match <= 5", "高匹配队列保持小而精。", "降低60%门槛会稀释目标。"),
            ("    apps_ok = 3 <= r.real_apps <= 5", "真实投递必须另计。", "READY不能算SUBMITTED。"),
            ("    receipts_ok = r.private_receipts == r.real_apps", "每次提交绑定私有回执。", "公开回执会泄露隐私。"),
            ("    return all((live_ok, queue_ok, apps_ok, receipts_ok))", "四项合取才通过。", "只看岗位数会误放行。"),
        ),
        (("岗位记录", "frozen dataclass", "record"), ("事实未知", "UNKNOWN—VERIFY", "Optional/Unknown"), ("去重", "set key", "Set<JobKey>"), ("不等价", "READY≠R-APP", "form open≠submitted")),
        (("15条R-JD、0投递：Career partial。", "训练分层计数。"), ("3条SUBMITTED无回执：降为待核实。", "训练状态字段不自证。"), ("长期加班或准证未知：拒绝或RESEARCH，不凑数。", "训练现实约束优先于数量目标。")),
        ("用全0的R-DEMO/R-JD/R-APP输入，确认Career不通过。", "把SAMPLE计入live_jds，负测应变红；恢复排除。"),
    ),
    Unit(
        5,
        "安全一票否决与零路径复核",
        "安全门像急停回路：一个旁路就足以否决整台系统",
        "静态Gate报告adapter_public_methods=[navigate_to]、unsafe_control_paths=0，记S；但fresh额外scope含tool:write_plc仍被Approval验证接受，否定句也进入Adapter，说明零路径结论未闭合。",
        "证明显式禁止函数名和Adapter公共面满足静态合同。",
        "不证明动态导入、网络、配置、插件、Prompt语义或广Scope没有旁路；真实ROS/工业协议/硬件均P。",
        "静态0、动态负测0、部署图审计和真实链raw必须分层；任一非0都否决。",
        "AST/接口 → 动态负测 → 配置/部署 → 真实观察 → 安全裁决。",
        "零路径必须证明每一层为零，不能从一层外推全部。",
        "veto",
        "六条零路径安全否决",
        "速度、Pose、设备写、伪审批、未知重发和自动投递任一非零即拒绝",
        (("/cmd_vel", "目标0", "static S"), ("任意Pose", "目标0", "部署P"), ("设备写", "extra scope红", "动态M"), ("伪审批", "未来签发红", "动态M"), ("未知重发", "目标0", "ROS P"), ("自动投递", "目标0", "未执行")),
        "把unsafe_control_paths=0写成生产安全认证",
        "多层安全裁决：静态与动态证据分别输入",
        (
            ("def safety_veto(e):", "安全裁决独立于评分。", "放进平均分会被抵消。"),
            ("    static_zero = e.unsafe_ast == 0", "只表达AST层。", "不能外推配置和网络。"),
            ("    dynamic_zero = e.red_dispatches == 0", "否定句与额外Scope必须为0。", "忽略动态行为会假绿。"),
            ("    deployment_zero = e.deployment_audit == 'PASS'", "部署层需要独立制品。", "手写字符串不可复现。"),
            ("    real_zero = e.real_runtime_raw is not None", "真实层要有目标raw。", "CLI存在不是目标运行。"),
            ("    return all((static_zero, dynamic_zero, deployment_zero, real_zero))", "四层全部满足才放行。", "缺一层仍应P/blocked。"),
        ),
        (("静态扫描", "ast", "AST visitor"), ("动态负测", "unittest/probe", "JUnit"), ("部署审计", "artifact hash", "SBOM/config audit"), ("不等价", "unsafe=0 S≠certified", "method absence≠no bypass")),
        (("AST找不到危险调用，仅记S。", "训练证据层次。"), ("extra scope接受write_plc，安全门否决。", "训练权限范围不能宽放。"), ("Action结果UNKNOWN，真实Goal状态未核对时不自动再发。", "训练未知物理状态优先。")),
        ("输入static0和dynamic红灯>0，确认安全裁决拒绝。", "删除dynamic_zero，负测应变红；恢复后diff。"),
    ),
    Unit(
        6,
        "证据抽查、关联标识与审计完整性",
        "审计日志像接力棒编号：每一棒都要知道谁传来、传给谁",
        "fresh离线Demo输出dispatch_count=1、audit_events=10、duplicate_is_replay=true；测试覆盖所有AuditEvent保持mission/request关联。",
        "证明单进程内存AuditLog在当前成功链和重放场景可关联，记M。",
        "不证明持久化、防篡改、跨进程并发、全局sequence恢复、隐私脱敏或生产日志管道；这些保持P。",
        "从request追到mission、approval、Action、inspection和audit，同时保留失败与重放事件。",
        "request_id → mission_id → approval_id → Action → inspection → AuditEvent。",
        "日志行数不是完整性；字段、顺序、关联与敏感边界要一起审。",
        "audit",
        "端到端关联链",
        "同一request与mission贯穿审批、Action、观察和10条内存审计事件",
        (("request", "request-demo-001", "入口"), ("mission", "mission-demo-001", "11字段"), ("approval", "approval-demo-001", "9字段"), ("Action", "dispatch=1", "Fake M"), ("audit", "events=10", "内存M")),
        "只看日志数量或把私有回执写入公开审计",
        "参考AuditLog核心：append-only内存事件与按Mission查询",
        (
            ("def append(self, mission_id, request_id, event, to_state):", "事件入口显式携带关联ID。", "从全局上下文猜ID会串单。"),
            ("    sequence = len(self._events) + 1", "当前实现使用全局单调序号。", "把它误当每Mission从1开始会错测。"),
            ("    item = AuditEvent(sequence, mission_id, request_id, event, to_state)", "构造不可变事件。", "缺result/attempt会削弱诊断。"),
            ("    self._events.append(item)", "仅追加，不原地覆盖。", "覆盖会丢历史。"),
            ("    return item", "返回本次确切事件。", "返回列表会扩大写权限。"),
            ("def for_mission(self, mission_id):", "按Mission读取快照。", "按自然语言搜索会误关联。"),
            ("    return tuple(e for e in self._events if e.mission_id == mission_id)", "输出tuple减少复核中修改。", "list仍可能被调用方改写。"),
        ),
        (("事件对象", "frozen dataclass", "record"), ("只追加", "list append", "append-only port"), ("只读视图", "tuple", "List.copyOf"), ("不等价", "内存日志≠防篡改", "sequence≠DB transaction")),
        (("成功链10事件且ID一致。", "训练关联核对。"), ("重放新增审计但dispatch仍1。", "训练证据增长与副作用不增长。"), ("多Mission共用全局sequence，不套局部1～N断言。", "训练先确定序号语义。")),
        ("运行Demo并保存JSON，核对dispatch1、audit10、replay true。", "把重放路径改成再次dispatch，计数负测应变红；恢复后diff。"),
    ),
    Unit(
        7,
        "失败分类与单一最小补救",
        "补救像急诊分诊：先处理最危险的一处，不同时开六台手术",
        "六类fresh红灯均可复现；其中恰好90秒后再次派发会产生第二个Action副作用，且当前结果错误写成SUCCEEDED。",
        "证明当前最高优先级可被压成一个明确的首红测试。",
        "不证明其他审批、语义和类型红灯已关闭；它们进入同一安全backlog但不并列为本周唯一P0。",
        "先按知识/代码/环境/证据/求职事实/范围分类，再冻结一个最小失败测试。",
        "观察 → 分类 → 影响副作用 → 选唯一P0 → 其余backlog。",
        "最高风险不是最显眼的缺口，而是会造成第二次物理副作用的缺口。",
        "decision",
        "单一P0决策",
        "exact-timeout二次派发是首红测试；其他五类红灯进入受控backlog",
        (("fresh reds=6", "先分类", "不同时修"), ("会二次派发？", "是", "最高风险"), ("P0", "exact timeout", "dispatch应为1"), ("Backlog", "approval/NL/type", "逐项失败测试")),
        "把完善MVP写成宽泛下一步",
        "W09唯一P0选择器：强制失败优先于W10入口",
        (
            ("def next_action(technical_passed, exact_timeout_red):", "输入当前强制门状态。", "从愿望清单选任务会漂移。"),
            ("    if exact_timeout_red:", "重复派发红灯最高优先。", "先修文档无法降低物理风险。"),
            ("        return 'test_exact_total_timeout_does_not_redispatch'", "输出一个可先变红的测试。", "返回多个测试会扩范围。"),
            ("    if not technical_passed:", "其余强制失败仍阻断W10。", "绕过Gate会把债带进下一周。"),
            ("        return 'fix_one_mandatory_w09_failure'", "保持单一补救。", "fix_all没有终点。"),
            ("    return 'tests/test_twin_state.py:first_red'", "只有Gate通过才进入W10。", "把未来测试写成已通过会造假。"),
        ),
        (("缺口枚举", "Enum", "enum"), ("优先级", "early return", "ordered policy"), ("首红测试", "unittest", "JUnit"), ("不等价", "backlog≠P0", "issue count≠severity")),
        (("exact timeout二次派发：代码Bug/P0。", "训练按副作用风险排序。"), ("ROS未运行：环境/证据P，不在周日安装。", "训练环境缺口与代码Bug分开。"), ("Career无实时JD：外部事实缺口，不降低门槛。", "训练技术与求职补救解耦。")),
        ("把六个红灯输入选择器，确认只返回exact-timeout测试。", "让选择器返回列表，单一动作断言应变红；恢复early return。"),
    ),
    Unit(
        8,
        "英文周报与可验证的项目叙事",
        "项目叙事像财务报表：每个强动词都要能追到凭证",
        "D07英语卡、术语和五句模板存在；本轮没有学习者本地播放、字幕、5分钟口述、录音、转写或80～120词日志。",
        "证明英文周报结构和诚实动词清单已准备，记S。",
        "不证明学习者能够脱离提示表达、音频可播放、Demo已录制或材料已发布；保持P/N。",
        "每句只陈述artifact、evidence、failure、boundary或next step，并绑定证据ID。",
        "事实句 → 证据ID → 范围限制 → 口述 → 回听修正。",
        "找不到证据路径的强动词必须降级或删除。",
        "narrative",
        "五句英文周报",
        "Artifact、Evidence、Failure、Boundary和Next Step各绑定一条真实凭证",
        (("Artifact", "fallback flow", "不说deployed"), ("Evidence", "39/39 M", "static S"), ("Failure", "exact timeout", "dispatch2 red"), ("Boundary", "ROS/JD/APP=P", "不升级"), ("Next", "one red test", "then stop")),
        "用production-ready或real robot掩盖Pending",
        "教学校验器：强声明必须绑定同类证据",
        (
            ("def honest_claim(verb, evidence, runtime_pending):", "逐句检查强动词。", "整段扫描难定位问题。"),
            ("    if not verb or not evidence:", "强声明和凭证都必须存在。", "空证据ID会成为口号。"),
            ("        return False", "缺失立即拒绝。", "自动补路径会伪造证据。"),
            ("    forbidden = {'deployed', 'production-ready', 'safety-certified'}", "列出当前禁用强动词。", "只禁一个词会被同义词绕过。"),
            ("    if runtime_pending and verb in forbidden:", "Pending与强部署动词互斥。", "P不能支持deployed。"),
            ("        return False", "错误叙事不进入周报。", "警告后继续会发布夸大材料。"),
            ("    return True", "仅通过最小一致性门。", "True仍不证明口述完成。"),
        ),
        (("声明对象", "frozen dataclass", "record"), ("词表", "frozenset", "Set.of"), ("证据ID", "string", "URI/hash"), ("不等价", "模板S≠口述M/R", "text pass≠video replay")),
        (("I verified 39 fallback tests.", "训练精确证据动词。"), ("I deployed a robot agent：拒绝并降级。", "训练Pending范围。"), ("CV、README、Demo三处数字不一致：以最弱共同事实修正。", "训练跨材料一致性。")),
        ("按五句模板写草稿，并为每句填写M/S/P证据ID。", "将P-ROS配给deployed，校验应拒绝；恢复诚实动词。"),
    ),
    Unit(
        9,
        "冻结W10唯一入口与防止范围漂移",
        "下一周入口像单轨道岔：当前Gate不绿，就不能把车扳向新线路",
        "W10教材目标测试路径已在题面中给出，但本轮没有创建或运行`tests/test_twin_state.py`；W09 exact-timeout强制红灯仍在。",
        "证明W10入口可以被写成条件计划。",
        "不证明W10测试文件存在、已运行或已通过；当前唯一首步仍是W09 exact-timeout失败测试。",
        "Technical强制项未过时先修一个W09首红；通过后才进入W10 Twin State。",
        "W09强制失败？是→修P0；否→运行W10首个红测。",
        "未来路径只能写成计划，不能提前写成证据。",
        "branch",
        "W09到W10的条件道岔",
        "当前强制红灯把入口留在W09；只有门绿后才转向Twin State首红测试",
        (("Technical Gate", "当前blocked", "fresh reds"), ("分支A", "先修W09 P0", "exact timeout"), ("分支B", "W10 first red", "尚未运行"), ("Backlog", "Fleet/VLA/UI", "不并行")),
        "同时启动Twin、Edge、Siemens和求职补救",
        "条件入口纯函数：只返回一个下一动作",
        (
            ("def w10_entry(technical_passed, mandatory_red):", "入口依赖当前证据。", "固定返回W10会绕门。"),
            ("    if mandatory_red or not technical_passed:", "任何强制红灯先留在W09。", "Career partial不等同技术红灯。"),
            ("        return 'W09:exact-timeout-first-red'", "当前只返回一个P0。", "返回宽泛refactor会漂移。"),
            ("    return 'W10:tests/test_twin_state.py:first-red'", "门绿后才记录W10入口。", "不得写passed。"),
        ),
        (("条件分支", "if/return", "guard clause"), ("唯一动作", "str", "sealed command"), ("Backlog", "tuple", "immutable list"), ("不等价", "计划≠运行", "path mention≠test result")),
        (("当前mandatory_red=True，返回W09 P0。", "训练Gate优先。"), ("Technical通过、Career partial，技术入口可转W10。", "训练双Gate解耦。"), ("发现安全旁路，即使39/39也留在W09。", "训练安全否决高于进度。")),
        ("输入当前blocked状态，确认只返回W09首红测试。", "强制返回W10路径，门负测应变红；恢复条件分支。"),
    ),
    Unit(
        10,
        "W09双Gate综合裁决与停止",
        "最终裁决像双钥匙保险柜：技术钥匙和求职钥匙各自记录，安全否决另有总闸",
        "fresh Technical基础为39/39 M、static S、Demo M，但六类动态红灯使Technical blocked；Career无R-DEMO/R-JD/R-APP，保持partial/P；ROS/Nav2/HW与W09真实Action均P。",
        "证明当前W09可以输出多维、无矛盾的最终状态。",
        "不证明学习者完成本周交付、真实发布或真实投递；Phase4总体仍partial/P。",
        "同时记录Technical、Career、安全、运行证据、唯一下一步和停止时间，不压成一个passed。",
        "Technical blocked + Career partial + runtime P + one P0 → overall partial/blocked → stop。",
        "诚实结论可以不漂亮，但不能互相矛盾。",
        "double_gate",
        "W09双Gate最终裁决",
        "Technical受六红灯阻断，Career缺R级事实；总体保持partial/blocked并停止",
        (("Technical", "BLOCKED", "39M+6red"), ("Career", "partial/P", "R证据0"), ("Safety", "not released", "runtime P"), ("Overall", "partial/blocked", "one P0")),
        "只写W09 passed或用加班补外部机会",
        "综合裁决：多维状态与单一P0",
        (
            ("def week09_decision(technical, career, safety, stopped):", "四个维度显式输入。", "单布尔会丢失partial。"),
            ("    if safety != 'PASS' or technical != 'PASS':", "安全或技术未过先阻断发布。", "Career分数不能抵消安全。"),
            ("        overall = 'partial/blocked'", "保留可继续学习但不可放行的状态。", "写passed会与红灯冲突。"),
            ("    elif career != 'PASS':", "技术绿但求职不足时单独partial。", "返工技术链无助于真实JD。"),
            ("        overall = 'partial/P'", "诚实记录外部事实缺口。", "把P四舍五入会造假。"),
            ("    else:", "仅双Gate和安全均绿进入最终分支。", "漏else会返回旧状态。"),
            ("        overall = 'passed'", "passed条件最严格。", "当前不得走到这里。"),
            ("    return {'technical': technical, 'career': career, 'overall': overall, 'stopped': stopped}", "保留维度和停止证据。", "只返回overall无法追责。"),
        ),
        (("多维结果", "dict/dataclass", "record"), ("状态枚举", "Enum", "enum"), ("停止证据", "timestamp", "Instant"), ("不等价", "overall partial≠隐藏失败", "score≠gate")),
        (("Technical blocked、Career partial：overall partial/blocked。", "训练多维裁决。"), ("Technical pass、Career partial：overall partial/P。", "训练不返工已过技术链。"), ("双Gate数量满足但泄露私有回执：安全否决。", "训练隐私也是发布强制项。")),
        ("用当前事实生成最终记录，确认没有任何R级求职或真实机器人结论。", "把technical设PASS但保留red=6，完整性断言应变红；恢复一致状态。"),
    ),
)


PALETTES = (
    ("#E6F1FB", "#185FA5", "#0C447C"),
    ("#EAF3DE", "#3B6D11", "#27500A"),
    ("#FAEEDA", "#BA7517", "#633806"),
    ("#EEEDFE", "#534AB7", "#3C3489"),
)


def rect(x: int, y: int, w: int, h: int, p: int, rx: int = 10) -> str:
    fill, stroke, _ = PALETTES[p % 4]
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>'


def txt(x: int, y: int, value: str, p: int = 0, size: int = 11, anchor: str = "middle", weight: int = 400) -> str:
    color = PALETTES[p % 4][2]
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}">{value}</text>'


def arrow(x1: int, y1: int, x2: int, y2: int, marker: str) -> str:
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>'


def card(x: int, y: int, w: int, title: str, line1: str, line2: str, p: int) -> list[str]:
    cx = x + w // 2
    return [rect(x, y, w, 66, p), txt(cx, y + 22, title, p, 12, weight=500), txt(cx, y + 42, line1, p), txt(cx, y + 58, line2, p)]


def visual(unit: Unit) -> str:
    marker = f"w9-{unit.n}-arrow"
    out = [
        '<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
        f'<title>{unit.svg_title}</title>',
        f'<desc>{unit.svg_desc}</desc>',
        f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>',
        txt(30, 25, unit.svg_title, 0, 14, "start", 500),
    ]
    nodes = unit.nodes
    if unit.kind in {"timeline", "audit"}:
        count = len(nodes)
        width = 112 if count == 5 else 140
        gap = 18 if count == 5 else 20
        start = 20 if count == 5 else 30
        for i, node in enumerate(nodes):
            x = start + i * (width + gap)
            out += card(x, 48, width, node[0], node[1], node[2], i)
            if i < count - 1:
                out.append(arrow(x + width + 3, 81, x + width + gap - 3, 81, marker))
        out += [rect(40, 154, 600, 48, 2), txt(60, 175, f"❌ {unit.risk}", 2, 11, "start", 500), txt(60, 191, "失败时保留P/blocked，不继续外部副作用", 2, 11, "start")]
        out += [rect(40, 222, 600, 48, 3), txt(60, 243, f"结论：{unit.summary}", 3, 11, "start", 500), txt(60, 259, "Java对照只迁移合同，不升级证据等级", 3, 11, "start")]
    elif unit.kind in {"mapping", "compare"}:
        for i, node in enumerate(nodes):
            x = 40 if i % 2 == 0 else 360
            y = 48 if i < 2 else 132
            out += card(x, y, 280, node[0], node[1], node[2], i)
        out += [rect(40, 224, 600, 48, 2), txt(60, 245, f"❌ {unit.risk}", 2, 11, "start", 500), txt(60, 261, unit.summary, 2, 11, "start")]
    elif unit.kind == "gate":
        for i, node in enumerate(nodes[:3]):
            x = 40 + i * 205
            out += card(x, 48, 170, node[0], node[1], node[2], i)
            out.append(arrow(x + 85, 118, 340, 160, marker))
        node = nodes[3]
        out += card(190, 166, 300, node[0], node[1], node[2], 3)
        out += [rect(40, 248, 600, 36, 2), txt(60, 271, f"❌ {unit.risk}", 2, 11, "start", 500)]
    elif unit.kind == "veto":
        for i, node in enumerate(nodes):
            x = 34 + (i % 3) * 216
            y = 45 + (i // 3) * 78
            out += card(x, y, 180, node[0], node[1], node[2], i)
        out += [rect(70, 218, 540, 54, 2), txt(340, 240, "任一路径非零 → 安全否决", 2, 12, weight=500), txt(340, 258, unit.summary, 2)]
    elif unit.kind == "decision":
        top = nodes[0]
        out += card(230, 42, 220, top[0], top[1], top[2], 0)
        out += [arrow(300, 112, 190, 150, marker), arrow(380, 112, 490, 150, marker)]
        for i, node in enumerate(nodes[1:3]):
            x = 70 if i == 0 else 390
            out += card(x, 154, 220, node[0], node[1], node[2], i + 1)
        out += [arrow(180, 224, 300, 245, marker), arrow(500, 224, 380, 245, marker)]
        node = nodes[3]
        out += [rect(230, 238, 220, 48, 3), txt(340, 259, node[0], 3, 12, weight=500), txt(340, 276, node[1], 3)]
    elif unit.kind == "narrative":
        for i, node in enumerate(nodes):
            y = 42 + i * 48
            out += [rect(74, y, 532, 38, i), txt(94, y + 24, str(i + 1), i, 12, "start", 500), txt(132, y + 24, node[0], i, 12, "start", 500), txt(300, y + 24, node[1], i, 11, "start"), txt(470, y + 24, node[2], i, 11, "start")]
        out += [txt(74, 292, "每句绑定一条证据；找不到路径就降级或删除", 2, 11, "start", 500)]
    elif unit.kind == "branch":
        top = nodes[0]
        out += card(230, 42, 220, top[0], top[1], top[2], 0)
        out += [arrow(285, 112, 180, 155, marker), arrow(395, 112, 500, 155, marker)]
        for i, node in enumerate(nodes[1:3]):
            x = 55 if i == 0 else 405
            out += card(x, 158, 220, node[0], node[1], node[2], i + 1)
        node = nodes[3]
        out += [rect(180, 244, 320, 40, 3), txt(340, 261, node[0], 3, 12, weight=500), txt(340, 278, node[1], 3)]
    else:  # double_gate
        for i, node in enumerate(nodes[:2]):
            x = 60 if i == 0 else 360
            out += card(x, 48, 260, node[0], node[1], node[2], i)
            out.append(arrow(x + 130, 118, 340, 162, marker))
        node = nodes[2]
        out += card(220, 166, 240, node[0], node[1], node[2], 2)
        out.append(arrow(340, 236, 340, 248, marker))
        node = nodes[3]
        out += [rect(190, 250, 300, 38, 3), txt(340, 267, node[0], 3, 12, weight=500), txt(340, 283, node[1], 3)]
    out.append('</svg>')
    return "\n".join(out)


def principles(unit: Unit) -> tuple[str, ...]:
    return (
        unit.summary,
        f"证据边界：{unit.not_proves}",
        f"风险“{unit.risk}”必须由失败测试或明确P阻断。",
        "M、S与各类R证据按事实类别映射，不能因分数或文件存在而升级。",
        "周日只选择一个最小动作，到90分钟保存并停止。",
    )


def render_unit(unit: Unit) -> str:
    code = "\n".join(row[0] for row in unit.code)
    table = ["| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |", "|---|---|---|---|"]
    for i, (line, why, wrong) in enumerate(unit.code, 1):
        table.append(f"| {i} | `{line.replace('|', chr(92) + '|')}` | {why} | {wrong} |")
    cases: list[str] = []
    for label, (body, takeaway) in zip(("简单案例", "中等案例", "困难案例"), unit.cases):
        cases += [f"### {label}", "", body, "", f"> **这一段想教会我什么**：{takeaway}", ""]
    java = ["| 概念 | Python | Java |", "|---|---|---|"] + [f"| {a} | `{b}` | `{c}` |" for a, b, c in unit.java_rows]
    return "\n".join([
        f"# 知识单元 {unit.n}：{unit.title}——“{unit.metaphor}”", "",
        f"## {unit.n}.0 运行验证（本机实测输出）", "",
        f"**实际发生了什么：** {unit.actual}", "",
        f"**证明了什么：** {unit.proves}", "",
        f"**没有证明什么：** {unit.not_proves}", "",
        f"## {unit.n}.1 开篇点题", "",
        f"**本单元教什么：** {unit.teaches}", "",
        f"**递进：** {unit.progression}", "",
        f"**一句总结：** {unit.summary}", "", visual(unit), "",
        f"> 这张图想钉住：{unit.summary}", "",
        f"## {unit.n}.2 逐行拆解", "", "#### 本单元代码锚点", "",
        f"说明：{unit.code_label}。", "", "```python", code, "```", "",
        "#### 逐行代码讲解", "", *table, "", *cases,
        f"## {unit.n}.3 知识点总结", "", *[f"- {item}" for item in principles(unit)], "",
        f"## {unit.n}.4 Java 对照表", "", *java, "",
        f"## {unit.n}.5 动手实验", "",
        f"- **正常/边界实验：** {unit.experiments[0]} 保存主体、环境、命令、退出码、raw与证据等级。",
        f"- **破坏实验：** {unit.experiments[1]} 记录红灯、调用次数、状态快照与恢复diff；不要触发真实外部投递或设备动作。",
    ])


HEADER = """# W09_D07 导师逐单元指导版（Java 工程背景 × 大白话 × 实测对账）

> **配套文档**：W09_D07_周复盘与休息、三向迁移版详细教程、双轨英语任务卡、W09每日终审、参考代码与测试、W08_D07导师版对照  
> **指导方式**：证据先行；双Gate分账；风险倒推；逐行解释；故障教学；Java迁移；周日只读  
> **学员画像**：熟悉Java工程，需要把Agent–ROS 2 Fallback MVP与求职证据做诚实收口  
> **硬性规则**：60～90分钟停止；不安装、不重构、不录制、不研究新JD、不点击投递、不把SAMPLE或Fallback冒充R级事实  
> **今日主题**：W09 Technical/Career双Gate、fresh安全红灯、唯一P0、W10条件入口与真正休息

## 0. 本机实测情况说明（诚实声明，先看这里）

### 0.1 证据主体与环境

```text
主体：指导者对共享W09参考副本的环境对账
环境：Ubuntu 24.04 WSL / Python 3.12.3
日期：2026-08-11（Asia/Shanghai）
参考目录：w09_inputs/W09_参考代码_静态与Fallback已验证
```

这不是学习者的独立完成证据，也不是课程日期2026-09-27当天的真实投递、Demo或机器人运行证据。

### 0.2 fresh命令与结果

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_static.py
PYTHONPYCACHEPREFIX=/tmp/w09_codex_pycache python3 -m compileall -q .
PYTHONDONTWRITEBYTECODE=1 python3 demo.py
python3 .w09_review/probe_w09_gaps.py
python3 .w09_review/probe_w09_career_gaps.py
```

- 全量参考测试：39/39，failure/error/skip=0，0.003s，exit 0，记M。
- 静态Gate：python_files=8、ast/contract/interface failures=0、unsafe_control_paths=0、passed=true，记S；compileall exit 0记S。
- 离线Demo：terminal=SUCCEEDED、result=OK、dispatch=1、audit_events=10、duplicate_is_replay=true，记M；输出自己明确ROS/Nav2/hardware=P。
- fresh负探针六类红灯：未来签发Approval、空approver_id、额外`tool:write_plc` scope、`confidence=True`被接受；`Do not inspect station_A`仍dispatch=1并OK；恰好90秒瞬态失败后又以timeout=0派发一次并最终OK。
- Career fresh红灯：倒序JD/检索日期仍进入READY、SAMPLE+SUBMITTED可绕预检进入Register、第6条申请仍被接受；bool类型门、trusted attestation与private receipt合同仅见静态缺口。
- ROS 2 Jazzy CLI与Docker 29.1.3是工具事实；当前graph只有无关industrial节点/Action，没有W09目标Action raw，因此R-ROS=P。
- 本轮没有本人Demo视频、实时JD原始页面或私有投递回执，因此R-DEMO/R-JD/R-APP=P；没有执行任何外部状态改变。

### 0.3 冻结安全边界

```text
Agent/LLM/VLM/API -> /cmd_vel = 0（目标；部署/真实链P）
Agent -> arbitrary Pose = 0
Agent -> PLC/OPC UA/Modbus write = 0
Prompt -> trusted approval = 0
UNKNOWN Action -> automatic second Goal = 0
Course/sample/template -> external application = 0
```

静态S不能独自证明这些目标；动态红灯、部署审计和真实运行必须分别有证据。

### 0.4 实测汇总

| 项目 | 结果 | 等级 | 当前结论 |
|---|---|---|---|
| W09参考测试 | 39/39、exit0 | M | 冻结Fallback主线可运行 |
| 静态Gate | 8文件、unsafe0 | S | 仅源码观察面 |
| 离线Demo | dispatch1、audit10、replay true | M | Fake链，不是ROS运行 |
| Technical负探针 | 六类可复现红灯 | RED/M | Technical强制项blocked |
| Career负探针 | 三类动态红灯+三类静态缺口 | RED/M+S | Career validator不完整 |
| ROS/Docker | CLI/daemon可用 | 工具事实 | W09目标链仍P |
| Demo/JD/投递 | 无本人raw | P | Career partial/P |
| 英语与时间盒 | 无学习者raw | P/N | 不冒充完成 |

> 当前诚实结论：Fallback基线为39 M + static S + demo M，但六类fresh红灯使W09 Technical Gate保持blocked；Career Gate为partial/P；Phase4总体partial/P。
"""


QUICK = """# 速查卡：W09双Gate周复盘

## 1. fresh事实

```text
tests=39/39 M, failure/error/skip=0
static=8 files, unsafe_control_paths=0 S
demo=dispatch1, audit10, replay=true M
fresh dynamic red classes=6
career dynamic reds=3; static contract gaps=3
R-DEMO/R-JD/R-APP/R-ROS=P
Technical=blocked; Career=partial/P
```

## 2. 六类动态红灯

| 红灯 | 当前行为 | 首要风险 |
|---|---|---|
| future-issued approval | 被接受 | 未生效审批可用 |
| empty approver_id | 被接受 | 身份记录不完整 |
| extra write scope | 被接受 | Scope扩权 |
| bool confidence | 被接受 | 类型漂移 |
| negated instruction | dispatch1+OK | 否定语义被忽略 |
| exact timeout boundary | dispatch2+OK | 第二个Action副作用 |

## 3. 双Gate

| Gate | 当前状态 | 原因 |
|---|---|---|
| Technical | blocked | 六类fresh强制红灯 |
| Career | partial/P | 无R-DEMO/R-JD/R-APP |
| Overall | partial/blocked | 不允许写W09 passed |

## 4. 唯一P0

在W09测试中先写`test_exact_total_timeout_does_not_redispatch`：第一条reply恰好耗尽总预算后必须终止为TIMED_OUT，Adapter累计dispatch仍为1，不能以timeout=0再次调用。该测试先红，再修边界；其余五类红灯进入受控backlog。

## 5. W10入口

只有W09 Technical强制项转绿，才运行`tests/test_twin_state.py`的首个失败测试。当前不创建、不运行、不声称通过。

## 6. 导师追问

1. 为什么39/39不能自动让Technical Gate通过？
2. M/S为什么不能升级为R-DEMO或R-APP？
3. 恰好90秒后再派发一次为什么比普通文档缺口危险？
4. 静态unsafe=0为什么不是安全认证？
5. READY、R-JD与R-APP分别需要什么事实？
6. 重放为什么可以新增审计却不能新增Action？
7. 当前唯一P0是什么？
8. 什么时候才允许进入W10？

## 7. 尚未证明

学习者独立复盘、90分钟停止、英文口述；真实LangGraph/LLM/VLM/API、W09 ROS Action/Nav2/TF、仿真、协议和硬件；部署无旁路；持久化防篡改审计；本人Demo视频、实时JD、真实投递与私有回执。

到90分钟保存证据、停止任务并休息。
"""


def main() -> None:
    sections = [HEADER]
    for unit in UNITS:
        sections += ["", "---", "", render_unit(unit)]
    sections += ["", "---", "", QUICK]
    content = "\n".join(sections).rstrip() + "\n"
    OUT.write_text(content, encoding="utf-8", newline="\n")
    print(
        f"wrote={OUT} bytes={OUT.stat().st_size} lines={len(content.splitlines())} "
        f"sha256={sha256(content.encode()).hexdigest()}"
    )


if __name__ == "__main__":
    main()
