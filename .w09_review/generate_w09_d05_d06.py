from __future__ import annotations

from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".w08_review"))
from generate_w09_d03_d04 import Unit, write_document


def C(line: str, why: str, wrong: str) -> tuple[str, str, str]:
    return line, why, wrong


def U(
    n: int,
    title: str,
    metaphor: str,
    actual: str,
    proves: str,
    not_proves: str,
    teaches: str,
    progression: str,
    summary: str,
    kind: str,
    visual_title: str,
    visual_desc: str,
    nodes: tuple[tuple[str, str, str], ...],
    risk: str,
    footer: str,
    code_label: str,
    code: tuple[tuple[str, str, str], ...],
    java_rows: tuple[tuple[str, str, str], ...],
    experiments: tuple[str, str],
) -> Unit:
    return Unit(
        n=n,
        title=title,
        metaphor=metaphor,
        actual=actual,
        proves=proves,
        not_proves=not_proves,
        teaches=teaches,
        progression=progression,
        summary=summary,
        visual_kind=kind,
        visual_title=visual_title,
        visual_desc=visual_desc,
        nodes=nodes,
        risk=risk,
        footer=footer,
        code_label=code_label,
        code_lang="python",
        code=code,
        java_rows=java_rows,
        experiments=experiments,
    )


D05_HEADER = r'''# W09_D05 导师逐单元指导版（Java 工程背景 · 本地演练 + 证据对账）

> **配套文档**：W09_D05 主题教程、三向迁移版、双轨英语任务卡、W09终审、参考工程与交付模板  
> **指导方式**：证据先行；简单→中等→困难；逐行解释；故障教学；Java迁移  
> **硬性规则**：本稿只做本地演练和证据设计；不录制、不上传、不搜索实时岗位、不联系招聘方、不点击投递  
> **今日主题**：Demo证据、当前JD、材料绑定、首批3～5份质量门与人工最终动作

## 0. 本机实测情况说明（诚实声明，先看这里）

### 0.1 证据主体与环境

```text
主体：指导者对共享W09参考副本的本地对账
环境：Ubuntu 24.04 WSL / Python 3.12.3
时间：2026-08-11T00:31:34+08:00
工作目录：w09_inputs/W09_参考代码_静态与Fallback已验证
```

这组结果只证明参考副本在该环境中的离线行为。学员没有在本轮录制或上传Demo，没有打开当前职位原页，没有联系任何公司或招聘方，也没有提交申请。

### 0.2 fresh命令与结果

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_static.py
PYTHONPYCACHEPREFIX=/tmp/w09_d05d06_pycache python3 -m compileall -q contracts.py audit.py pipeline.py career.py demo.py tests scripts
python3 demo.py
python3 .w09_review/probe_w09_gaps.py
python3 .w09_review/probe_w09_career_gaps.py
```

- 回归：Ran 39 tests in 0.002s，failure=0、error=0、skip=0、exit 0，记M。
- 静态门：python_files=8、四类failure=0、unsafe_control_paths=0、exit 0，记S；compileall exit 0，记S。
- Fallback Demo：`SUCCEEDED`、dispatch=1、audit=10、duplicate replay=true，记M；ROS 2、Nav2、仿真、硬件仍为P。
- 动态红灯M：未来签发审批、空approver_id、含`tool:write_plc`的额外scope、bool confidence均被接受；否定句`Do not inspect station_A`仍dispatch=1且OK；90秒等号边界在瞬态失败后再次派发并最终OK。
- 职业合同红灯M：bool skill-match被接受、`retrieved_at`早于发布日期被接受、SAMPLE/SUBMITTED可绕过`validate_job_record`进入register、第6份申请被接受；代码中不存在可信人工最终点击证明或私密回执合同。
- 真实R-DEMO、R-JD、R-APP均为P/N。本稿不会为了补证据而执行外部动作。

### 0.3 D05 外部动作红线

```text
local rehearsal -> recording/upload = 0
template/SAMPLE -> current vacancy fact = 0
READY_FOR_HUMAN -> automatic submit/contact = 0
public repository -> private receipt/personal data = 0
fallback M/S -> ROS/Nav2/hardware claim = 0
unknown submission result -> automatic retry = 0
```

### 0.4 实测汇总

| 观察面 | 结果 | 等级 | 不能外推 |
|---|---|---|---|
| 参考回归 | 39/39 | M | 不等于真实机器人或求职行为 |
| static/compile | 8文件、0问题、exit 0 | S | 不等于部署无旁路 |
| Fallback Demo程序 | dispatch1/audit10/replay true | M | 不等于已录屏或公开可访问 |
| 运行红探针 | 审批/否定句/等号超时等6类红灯 | 红/M | 绿色总数不能吞掉它们 |
| Career红探针 | 分数/日期/SAMPLE/上限/证明合同缺口 | 红/M+S | register键不等于真实投递 |
| R-DEMO/R-JD/R-APP | 没有真实raw | P/N | 模板和SAMPLE不能升级 |
| 外部动作 | 未执行 | N | 不录制、上传、联系或投递 |

> 当前结论：D05可以教授“怎样准备证据与人工动作前检查”，不能宣称“Demo已公开”或“首批申请已发出”。'''


D05_UNITS = (
    U(
        1,
        "外部动作最终确认——程序停在READY_FOR_HUMAN",
        "机场值机能把材料准备好，登机仍由本人拿证件过闸",
        "参考工程没有网络投递或上传端口；本轮也没有调用浏览器、邮件、招聘平台或录屏工具。",
        "证明本地教学可以把技术检查与外部动作分开，并设计一个无副作用的人工交接状态。",
        "不证明学习者已经看过最终页面、同意公开内容、完成录制或点击Submit；这些均为P/N。",
        "把‘可准备’、‘可交给本人确认’与‘已经发生’写成三个不同状态。",
        "本地检查 → 风险清单 → READY_FOR_HUMAN → 本人另行决定",
        "程序的最高权限是准备一份核对单，不是替人按下录制、上传或投递按钮。",
        "flow",
        "外部动作四段式：本地准备之后必须停手",
        "本地检查与人工决定按真实先后排列；最后一步不由程序执行",
        (("LOCAL", "校验材料", "无外部副作用"), ("REVIEW", "列出风险", "显示待确认项"), ("READY", "交给本人", "不代表已同意"), ("HUMAN", "另行决定", "程序停止")),
        "把READY_FOR_HUMAN写成SUBMITTED",
        "Java对照：Service返回Decision；Controller不偷偷调用外部客户端",
        "教学目标合同（P）：函数只返回人工交接决策，不包含外部客户端",
        (
            C("def external_action_decision(ctx):", "把外部动作判断集中在纯函数，便于审计。", "散落判断容易让某个分支偷偷上传。"),
            C("    if not ctx.local_checks_passed:", "本地合同未绿时先失败关闭。", "跳过会把未校验材料交给外部系统。"),
            C("        return 'BLOCKED'", "明确阻断且不触发副作用。", "返回模糊False可能被调用方忽略。"),
            C("    if not ctx.final_human_confirmation:", "外部动作需要独立、当下的人类确认。", "把配置默认值当确认会形成自动投递。"),
            C("        return 'READY_FOR_HUMAN'", "材料齐全也只进入人工交接态。", "写成SUBMITTED会制造事实。"),
            C("    return 'HUMAN_MAY_ACT_OUTSIDE_PROGRAM'", "即使确认存在，函数仍不替人执行。", "在这里调用网络客户端会越过任务授权。"),
        ),
        (("纯决策", "返回字符串/Enum", "enum + pure service"), ("外部端口", "本稿不存在", "no WebClient bean"), ("人工确认", "独立Context", "authenticated UI action"), ("不等价", "READY≠SUBMITTED", "validated DTO≠sent request")),
        ("用三个ctx分别得到BLOCKED、READY_FOR_HUMAN和HUMAN_MAY_ACT_OUTSIDE_PROGRAM，确认网络调用计数恒为0", "故意把READY分支改成SUBMITTED，安全断言应变红；恢复后确认调用图仍无外部端口"),
    ),
    U(
        2,
        "JobRecord冻结与私密Application事实分账",
        "职位档案像图书卡，借阅回执是另一张只属于本人的票据",
        "`JobRecord`源码冻结16字段；APPLICATION_TRACKER模板另含submitted_at、channel、follow_up等私密字段。当前没有可信点击证明与私密回执类型。",
        "证明16字段本地职位记录的结构S，以及测试夹具的校验行为M。",
        "不证明任何字段来自当前职位原页，也不证明application_result=SUBMITTED对应真人最终点击。",
        "让公共职位事实、材料版本和私密投递事实各有所有者，禁止一张表兼任全部证据。",
        "16字段JobRecord → 本地Decision → 18+私密事实 → 可信人工证明",
        "数据类能冻结字段，却不能凭空生成真实来源、真实点击或真实回执。",
        "compare",
        "四类记录平级分账：结构不等于现实",
        "职位事实、材料版本、私密事实与人工证明各自保留来源和权限",
        (("JOB", "16字段", "源码结构S"), ("MATERIAL", "三版本", "本地绑定"), ("PRIVATE", "提交时间", "私密保存"), ("ATTEST", "最终点击", "当前缺口P")),
        "仅改application_result就宣称已投递",
        "Java对照：record保证形状，不保证数据库行来自真人行为",
        "参考源码中的JobRecord完整16字段锚点；逐行覆盖每个语义字段",
        (
            C("class JobRecord:", "定义冻结职位记录的语义边界。", "用无模式dict会让字段悄悄漂移。"),
            C("    company: str", "记录公司主体。", "缺失会无法去重和归档。"),
            C("    role_title: str", "记录具体岗位标题。", "只写关键词无法回溯原岗。"),
            C("    role_url: str", "绑定职位原页。", "搜索结果页不能替代原页证据。"),
            C("    jd_published_date: str", "保存发布日期。", "与抓取日混写会掩盖陈旧岗位。"),
            C("    retrieved_at: str", "保存本人检索日期。", "缺它无法判断证据新鲜度。"),
            C("    source_name: str", "标识官方站或招聘渠道。", "渠道身份不清会误认雇主。"),
            C("    source_url: str", "绑定来源入口。", "无入口无法复核检索路径。"),
            C("    required_skills: tuple[str, ...]", "冻结must-have原文集合。", "自由改写会降低要求强度。"),
            C("    evidence_skills: tuple[str, ...]", "只列可指向证据的技能。", "把愿望写成技能会污染简历。"),
            C("    skill_match_percent: int", "保存可解释的匹配分。", "当前bool被接受，需加严格类型门。"),
            C("    pass_or_work_authorization: str", "对准工作许可事实。", "猜测资格会形成高风险陈述。"),
            C("    salary_text: str", "只保存来源明确的薪资文本。", "自行推断会制造市场事实。"),
            C("    overtime_oncall: str", "保留值班与加班边界。", "忽略会破坏个人筛选条件。"),
            C("    resume_version: str", "绑定实际使用的简历版本。", "缺版本无法复盘哪份材料生效。"),
            C("    application_result: str", "记录工作流状态。", "状态字符串本身不是提交证据。"),
            C("    sample: bool = False", "区分SAMPLE与真实记录。", "register当前可绕validate接收SAMPLE/SUBMITTED，是红灯。"),
        ),
        (("冻结结构", "@dataclass(frozen=True)", "record"), ("私密事实", "单独store", "private aggregate"), ("证明来源", "trusted context", "authenticated principal"), ("不等价", "字段值≠真实事件", "DTO≠external receipt")),
        ("列出16字段并与tracker列做差集，明确哪些只能私密保存；不填任何真实个人数据", "构造SAMPLE/SUBMITTED直接调用register，观察当前被接受的红灯；不要据此创建真实申请"),
    ),
    U(
        3,
        "R-DEMO证据包——可访问、可回放、隐私三门合取",
        "舞台脚本不是演出录像，录像文件也不是观众能打开的链接",
        "`demo.py`本地输出SUCCEEDED、dispatch1、audit10与replay=true；DEMO_SCRIPT_EN只是模板。本轮没有录屏、音频回放、公开链接或隐私复核。",
        "证明Fallback演示程序M以及脚本/清单文件存在S。",
        "不证明R-DEMO：没有录制raw、公开可访问检查、回放确认、时长、音频和隐私观察。",
        "把‘程序能跑’与‘Demo证据可被第三方复核’拆成两层门。",
        "程序raw → 录制计划 → 本人录制 → 回放/隐私检查 → 可访问性",
        "M级终端输出是Demo素材，不是R-DEMO本身；本轮只停在素材与验收清单。",
        "gate",
        "R-DEMO三门：内容、回放与访问必须同时成立",
        "本地程序、回放隐私和第三方访问三条证据缺一不可；当前只完成本地程序",
        (("CONTENT", "正常+失败", "当前程序M"), ("REPLAY", "音画可读", "本轮未做P"), ("ACCESS", "隐身可开", "本轮未做P"), ("R-DEMO", "三门合取", "当前P/N")),
        "用本地SUCCEEDED冒充公开视频",
        "Java对照：JUnit输出是素材；发布制品还需独立验收记录",
        "教学目标证据判定（P）：只聚合元数据，不录屏、不上传",
        (
            C("def demo_evidence_level(e):", "用纯函数集中Demo证据升级规则。", "文字自行升级会出现假R-DEMO。"),
            C("    if not e.local_program_raw:", "没有本地程序raw先保持P。", "只有脚本模板不能证明程序能跑。"),
            C("        return 'P'", "缺底层素材立即停止。", "继续计算会被空链接误导。"),
            C("    if not e.recorded_by_learner:", "录制主体必须是学习者。", "参考视频不能证明本人完成。"),
            C("        return 'MATERIAL_ONLY'", "明确停在素材层。", "直接返回R-DEMO会跨观察面。"),
            C("    if not (e.replayed_ok and e.privacy_ok and e.public_access_ok):", "回放、隐私与访问三门严格合取。", "用or会让任一单门替代完整证据。"),
            C("        return 'P'", "任一观察面缺失就不升级。", "容错升级会泄露隐私或产生死链。"),
            C("    return 'R-DEMO'", "只有全部真实raw齐全才授予具体R级。", "模糊R会掩盖是哪一观察面。"),
        ),
        (("本地raw", "subprocess结果记录", "ProcessBuilder log"), ("录制主体", "trusted metadata", "authenticated user"), ("发布验收", "三门and", "allOf predicates"), ("不等价", "script≠recording", "test log≠published demo")),
        ("用全False元数据运行判定，结果应为MATERIAL_ONLY或P；只设计字段，不进行录制/上传", "把三门and改成or，缺隐私或访问仍升级的负测应变红；恢复后确认R-DEMO仍为P/N"),
    ),
    U(
        4,
        "R-JD新鲜度与原页证据——检索日不能早于发布日期",
        "车票上的发车日和验票日必须能对上，搜索摘要不是原始车票",
        "源码验证URL和ISO日期形状，但fresh探针证明`retrieved_at=2026-09-24`、`published=2026-09-25`仍被接受。本轮没有打开任何当前JD。",
        "证明URL/日期格式测试M，并动态证伪日期先后约束。",
        "不证明任一岗位仍在招聘、页面今日可访问、雇主关系、MOM规则或岗位事实；R-JD保持P/N。",
        "职位证据要同时回答来源是谁、原页在哪里、何时发布、何时由谁检索。",
        "原页URL → 发布日期 → 检索日期 → 事实字段 → 人工复核",
        "两个合法日期字符串仍可能构成不可能的时间线；格式绿不等于新鲜度绿。",
        "timeline",
        "JD时间线：发布日期必须不晚于本人检索日",
        "按来源打开、发布日期、检索日期和人工复核的真实顺序记录；当前无真实岗位",
        (("SOURCE", "原页而非摘要", "当前P"), ("PUBLISHED", "页面标注", "当前P"), ("RETRIEVED", "本人日期", "当前P"), ("REVIEW", "事实复核", "不自动抓取")),
        "只验ISO格式却接受倒置日期",
        "Java对照：LocalDate解析成功不代表业务先后关系成立",
        "目标日期门（P）：弥补当前源码只验格式、不验顺序的红灯",
        (
            C("def validate_jd_dates(published, retrieved):", "把JD时间先后作为独立业务门。", "依赖UI排序会被绕过。"),
            C("    published_day = date.fromisoformat(published)", "先解析发布日期。", "字符串字典序不应承担日期语义。"),
            C("    retrieved_day = date.fromisoformat(retrieved)", "再解析本人检索日。", "把两者写反会接受未来发布。"),
            C("    if retrieved_day < published_day:", "明确拒绝检索早于发布。", "当前源码缺这一门，fresh已证伪。"),
            C("        raise ValueError('retrieval precedes publication')", "用稳定错误暴露红灯。", "静默修正日期会伪造来源事实。"),
            C("    return published_day, retrieved_day", "返回已解析值供后续复核。", "返回原字符串会重复解析并漂移。"),
        ),
        (("日期解析", "date.fromisoformat", "LocalDate.parse"), ("业务顺序", "retrieved>=published", "!retrieved.isBefore"), ("来源", "人工原页raw", "human-reviewed URI"), ("不等价", "URL有效≠岗位当前", "URI parse≠vacancy exists")),
        ("本地构造同日、次日和倒置三组日期；倒置必须失败，但不访问任何实时岗位", "删除顺序门，fresh倒置探针应再次显示accepted=true；恢复目标测试并把R-JD继续保留P"),
    ),
    U(
        5,
        "按岗位绑定简历、求职信与Demo版本",
        "发货单必须写清箱号，不能只说‘我发了最新版’",
        "CV、Cover Note与Demo脚本模板存在；JobRecord只冻结resume_version，tracker模板另有cover_note_version和demo_version。本轮没有生成或发送岗位定制材料。",
        "证明模板字段和版本化设计S。",
        "不证明三份材料已针对某个当前JD定制，也不证明链接可访问或陈述均由本人复核。",
        "让每个强陈述都绑定具体证据路径，并让三份材料与同一职位记录可追溯。",
        "JD must-have → evidence map → 三材料版本 → 本人复核 → READY_FOR_HUMAN",
        "‘最新版’不可审计；岗位、材料版本和证据路径必须组成不可含糊的绑定。",
        "flow",
        "材料绑定链：一条JD事实只流向有证据的陈述",
        "JD要求、证据映射、版本包与人工交接按真实准备顺序排列，不代表已发送",
        (("JD", "must-have", "当前原页P"), ("MAP", "要求→证据", "缺口明示"), ("BUNDLE", "CV/Note/Demo", "精确版本"), ("HANDOFF", "本人复核", "未发送")),
        "为迎合JD新增无证据强技能",
        "Java对照：不可变MaterialBundle像版本化发布DTO，不是已发送回执",
        "教学目标材料包（P）：本地绑定三个版本与证据映射，不发送",
        (
            C("def build_material_bundle(job, mapping, versions):", "以职位记录作为定制入口。", "脱离JD会产生泛化套话。"),
            C("    if set(mapping) != set(job.required_skills):", "每个must-have都必须被回答。", "漏项会在材料中制造选择性证据。"),
            C("        raise ValueError('requirement mapping incomplete')", "映射不完整时停止。", "自动补空字符串会掩盖缺口。"),
            C("    if any(not path for path in mapping.values()):", "证据路径不能为空。", "用技能名称代替证据会循环论证。"),
            C("        raise ValueError('evidence path missing')", "无证据的强陈述失败关闭。", "继续生成会污染简历。"),
            C("    return MaterialBundle(job.role_url, *versions, mapping)", "把岗位URL、三版本和映射冻结在同一包。", "只写latest会丢失实际发送版本。"),
        ),
        (("不可变包", "frozen dataclass", "record"), ("映射完整性", "set equality", "Set.equals"), ("版本", "explicit string", "artifact version"), ("不等价", "bundle≠submission", "release DTO≠HTTP receipt")),
        ("用虚构本地Job夹具构造完整与缺一项映射，确认缺项被拒；不要为真实公司生成材料", "把映射判断从集合相等改成子集，遗漏must-have的负测应变红；恢复并确认外部调用为0"),
    ),
    U(
        6,
        "60%门槛、UNKNOWN—VERIFY与加班边界",
        "候选岗位像体检表：未知项要复查，红线项不能被总分平均掉",
        "`decide_job`动态覆盖低于60拒绝、三项UNKNOWN进入RESEARCH、chronic overtime拒绝以及合格夹具READY；bool匹配分仍是fresh红灯。",
        "证明离线决策分支M及60%阈值的当前行为。",
        "不证明匹配分计算正确、未知项已从原页核实、工作许可可行或加班文化真实。",
        "把总分、未知事实和个人红线作为独立门，而不是压成一个看似精确的数字。",
        "结构校验 → SAMPLE门 → 加班红线 → 60% → UNKNOWN → READY",
        "高匹配不能覆盖长期加班红线，READY也只是研究完成的本地状态。",
        "flow",
        "岗位决策门序：红线优先于总分",
        "现有纯函数的真实判断顺序从结构、SAMPLE、加班、分数到未知项；READY不触发投递",
        (("VALID", "结构先验", "错误即REJECT"), ("BOUNDARY", "长期加班", "独立否决"), ("MATCH", "至少60", "bool是红灯"), ("UNKNOWN", "VERIFY", "未清不READY")),
        "用72分掩盖长期加班或未知许可",
        "Java对照：Specification链逐项否决；总分不是万能Comparator",
        "参考源码decide_job核心分支；保留当前顺序与证据边界",
        (
            C("errors = validate_job_record(record)", "先做结构校验。", "脏字段进入策略会产生误导原因。"),
            C("if errors:", "任何结构错误都优先处理。", "只看首错会丢审计信息。"),
            C("    return JobDecision('REJECT', tuple(errors))", "结构失败不进入研究队列。", "默认READY会奖励缺字段。"),
            C("if record.sample:", "SAMPLE永远单独分流。", "样例会被误作当前岗位。"),
            C("    return JobDecision('SAMPLE_ONLY', ('replace every SAMPLE field',))", "提示必须替换全部样例事实。", "只改公司名仍会残留伪事实。"),
            C("if 'chronic' in record.overtime_oncall.casefold():", "长期加班是独立红线。", "放到分数后可能被高匹配覆盖。"),
            C("    return JobDecision('REJECT', ('chronic overtime risk',))", "红线直接拒绝。", "写成RESEARCH会诱导继续投入。"),
            C("if record.skill_match_percent < 60:", "冻结最低must-have匹配门。", "当前严格类型缺失，True会被当1。"),
            C("    return JobDecision('REJECT', ('must-have match below 60%',))", "低匹配停止定制。", "继续写材料会浪费时间。"),
            C("if UNKNOWN in (record.pass_or_work_authorization, record.salary_text, record.overtime_oncall):", "任一现实关键项未知就研究。", "把UNKNOWN当空白会错误READY。"),
            C("    return JobDecision('RESEARCH', ('verify real-world fields',))", "明确下一步是核实，不是申请。", "自动投递会越过现实事实门。"),
            C("return JobDecision('READY', ('evidence-backed high-match record',))", "所有本地门绿才READY。", "READY仍不是SUBMITTED或R-APP。"),
        ),
        (("规则链", "guard clauses", "Specification chain"), ("未知值", "UNKNOWN—VERIFY", "sealed status"), ("阈值", "int >= 60", "primitive validation"), ("不等价", "READY≠apply", "eligible≠submitted")),
        ("用本地夹具覆盖59/60、UNKNOWN与chronic，保存每个Decision原因；不访问真实岗位", "传入True作为skill_match_percent，记录当前被接受的红灯；为目标合同补type(x) is int红测"),
    ),
    U(
        7,
        "幂等去重与未知提交结果——相同键不能成为盲目重试许可证",
        "快递回执丢了不能再寄一箱，先查单号而不是重复下单",
        "ApplicationRegister对`company.casefold().strip()+role_url.strip()`去重；测试证明同键第二次拒绝M。fresh探针还证明SAMPLE可绕校验进入register且第6份被接受。",
        "证明当前进程内精确键重复拒绝M。",
        "不证明跨进程/数据库幂等、公司别名归一化、URL跟踪参数归一化、可信人工提交、未知结果查询或3～5上限。",
        "把‘是否重复’和‘是否真的提交’分开；未知结果只能进入人工查询态，绝不能自动重试。",
        "人工证明 → 合法记录 → 规范键 → 原子登记 → 未知结果人工查询",
        "去重集合只防同进程同键重复，不能证明首笔真实发生，更不能授权自动重试。",
        "gate",
        "投递登记四门：真实性在幂等之前",
        "人工证明、记录校验与规范键共同进入原子登记；当前源码只实现末端窄版集合",
        (("ATTEST", "真人最终点击", "当前缺口P"), ("VALID", "非SAMPLE", "当前可绕过"), ("KEY", "公司+URL", "进程内M"), ("REGISTER", "原子+上限", "当前窄版")),
        "未知提交结果自动重试或先登记后校验",
        "Java对照：Set.add不是事务Outbox，也不是外部平台回执",
        "参考源码ApplicationRegister.add完整锚点；逐行标出已证与缺口",
        (
            C("def add(self, record: JobRecord) -> None:", "登记入口只接收结构化记录。", "接收散乱参数会让键与状态不一致。"),
            C("    if record.application_result != 'SUBMITTED':", "当前只按字符串检查SUBMITTED。", "没有可信Context时调用方可自填该值。"),
            C("        raise ValueError('only SUBMITTED records enter the register')", "非SUBMITTED在本地拒绝。", "返回False可能被忽略。"),
            C("    key = (record.company.casefold().strip(), record.role_url.strip())", "对公司大小写/空白做窄归一化并绑定URL。", "不含URL会把同公司不同岗误判重复。"),
            C("    if key in self._keys:", "进程内查询同键。", "检查写入不原子时并发可双登记。"),
            C("        raise ValueError('duplicate application')", "重复明确失败。", "把缓存首结果当新提交会污染计数。"),
            C("    self._keys.add(key)", "当前只写内存集合。", "它不保存回执、时间、渠道，也无3～5上限。"),
        ),
        (("窄幂等", "set", "HashSet"), ("持久幂等", "DB unique/CAS", "unique index+transaction"), ("未知结果", "MANUAL_QUERY", "manual reconciliation"), ("不等价", "key exists≠submitted", "row exists≠external receipt")),
        ("用同公司不同大小写与同URL本地夹具验证第二次拒绝；只观察内存计数", "用SAMPLE/SUBMITTED直接add并添加第6条，保存当前accepted红灯；不据此进行真实投递"),
    ),
    U(
        8,
        "公开仓库与私密投递回执隔离",
        "展柜里放作品说明，保险柜里放身份证和交易回执",
        "模板明确私密tracker与公开项目叙事边界；static gate只扫描Python控制路径，不扫描秘密、个人信息或Git历史。",
        "证明模板中存在隐私检查要求S。",
        "不证明当前仓库、历史提交、截图、视频窗口或未来上传物已经完成秘密扫描；真实公开访问仍为P。",
        "先分类公开/私密/禁止，再做本地扫描；任何不确定字段默认留在私密区。",
        "字段分类 → 本地扫描 → 人工复核 → 公开候选 → 私密回执单独保存",
        "公开作品需要可验证技术事实，投递回执需要最小权限；二者不能放在同一证据包。",
        "layers",
        "四层资料域：公开价值与私密证明不混放",
        "从公开叙事到禁止秘密按敏感度分层；层级不表达自动发布顺序",
        (("PUBLIC", "README/架构", "无个人回执"), ("PRIVATE", "tracker/receipt", "最小权限"), ("FORBIDDEN", "token/地址", "永不公开"), ("UNKNOWN", "先按私密", "人工判定")),
        "把截图里的邮箱、token或回执推到公开仓库",
        "Java对照：DTO视图隔离优于在序列化后再遮盖字段",
        "教学目标隐私门（P）：只返回本地扫描结论，不执行git add或上传",
        (
            C("def public_artifact_ok(files, scanner):", "将公开候选文件作为显式输入。", "扫描整个磁盘会越权且难复现。"),
            C("    findings = scanner.scan(files)", "本地扫描返回结构化发现。", "只靠肉眼容易漏token和窗口信息。"),
            C("    if findings.secrets:", "任何秘密命中都阻断。", "先遮盖后上传可能保留历史对象。"),
            C("        return False, 'SECRET_FOUND'", "返回稳定原因且不修改文件。", "自动删除会破坏用户资料。"),
            C("    if findings.personal_or_receipt_data:", "个人信息与投递回执同样阻断公开。", "回执是R-APP私密证据，不是作品素材。"),
            C("        return False, 'PRIVATE_DATA_FOUND'", "要求人工转移到私密存储。", "自动上传到私有仓也超出本稿授权。"),
            C("    return True, 'READY_FOR_HUMAN_REVIEW'", "扫描绿后仍需人工复核。", "写成PUBLISHED会制造外部事实。"),
        ),
        (("公开视图", "allowlist files", "public DTO"), ("秘密扫描", "local scanner", "secret scanner"), ("私密仓", "separate permissions", "restricted repository"), ("不等价", "scan green≠published", "validation≠deployment")),
        ("对纯虚构的临时文件名列表运行Fake scanner，确认秘密和回执两类都阻断；不触碰真实私密目录", "让scanner漏报PRIVATE_DATA，负测应变红；恢复后确认返回值仍是READY_FOR_HUMAN_REVIEW"),
    ),
    U(
        9,
        "首批3～5份质量上限与强制停止",
        "首批投递像小批量试产，先看缺陷而不是把机器开到满负荷",
        "课程要求3～5份高质量定向申请，但当前ApplicationRegister没有批次上限；fresh探针第6份被接受。本轮真实申请数为0。",
        "证明当前上限缺失的动态红灯M。",
        "不证明存在3个当前高匹配JD、三套定制材料、真实人工点击、回执或跟进；不足3份时只能诚实保持partial/P。",
        "质量门与数量上限一起工作：少于3不伪造，多于5不自动继续。",
        "合格候选 → 材料核对 → 人工动作候选 → 私密回执 → 3～5停止",
        "‘目标3～5’是安全停止条件，不是要求系统凑数，更不是自动批量投递许可。",
        "timeline",
        "小批量时间线：最多五份后强制停止复盘",
        "合格候选、材料复核、本人动作、私密回执与批次停止按真实先后排列；当前计数为0",
        (("QUALIFY", "门槛全绿", "当前JD为0"), ("REVIEW", "逐岗材料", "不批量生成"), ("HUMAN", "本人决定", "程序不点击"), ("STOP", "3～5复盘", "第6条阻断")),
        "为了凑够3份降低门槛或第6份继续",
        "Java对照：BatchPolicy是业务约束，不是List.size的事后提示",
        "目标批次门（P）：在任何外部动作前检查质量与上限",
        (
            C("def batch_decision(qualified, submitted_count):", "将合格性与已确认数量同时输入。", "只看数量会奖励低质量记录。"),
            C("    if not qualified:", "任何岗位质量门失败先阻断。", "为了凑数继续会污染反馈。"),
            C("        return 'REJECT_RECORD'", "拒绝单条而不修改计数。", "先加计数再拒绝会造成幽灵申请。"),
            C("    if submitted_count >= 5:", "五份是首批硬上限。", "当前源码缺此门，第6份被接受。"),
            C("        return 'STOP_AND_REVIEW'", "达到上限进入复盘。", "自动开下一批会放大错误材料。"),
            C("    return 'READY_FOR_HUMAN'", "上限内也只交给本人。", "写成AUTO_SUBMIT会越过任务边界。"),
        ),
        (("批次策略", "pure decision", "domain policy"), ("计数来源", "trusted receipts", "repository count"), ("强制停止", "STOP_AND_REVIEW", "circuit breaker"), ("不等价", "0≠失败", "no data≠negative result")),
        ("用0、4、5三个本地计数夹具，确认5返回STOP；真实申请数继续记录0", "运行现有register添加第6条，保存accepted红灯；不创建任何外部申请来‘验证’上限"),
    ),
    U(
        10,
        "D05合取门——技术红灯与求职证据分别阻断",
        "起飞检查单每一项都要勾，不能用‘发动机能转’代替护照、天气和塔台许可",
        "fresh基线包含39项绿色、static绿色与Fallback Demo绿色，同时存在审批、否定句、等号超时和Career合同红灯；R-DEMO/R-JD/R-APP均无真实raw。",
        "证明可以构造逐项合取的本地preflight，并清楚列出阻断原因。",
        "不证明技术门已通过，更不证明职业门已通过；也不授权录制、上传、联系或投递。",
        "让每个硬项单独显示，不用一个`runtime_ok`或总分吞掉红灯。",
        "技术绿项与技术红灯分列 → R-DEMO → R-JD → R-APP → 外部动作恒0",
        "D05当前结论是BLOCKED/READY_TO_PREPARE，不是READY_TO_SUBMIT；缺证据和红灯都必须可见。",
        "gate",
        "D05总门：四组条件严格合取且外部动作恒零",
        "参考回归、技术红灯、真实职业观察面共同进入本地决策；任何缺口都保持阻断",
        (("BASELINE", "39M+staticS", "仅离线基线"), ("RED", "六类技术红灯", "未关闭"), ("CAREER", "R三项", "全部P/N"), ("DECISION", "BLOCKED", "外部动作0")),
        "用39/39一个布尔值吞掉全部硬项",
        "Java对照：每项RequirementResult合取，不能用健康检查总绿代替安全case",
        "D05本地总门目标合同（P）：显式列出每个硬条件且永不执行外部动作",
        (
            C("def d05_preflight(g):", "总门接收结构化逐项结果。", "一个runtime_ok会隐藏具体红灯。"),
            C("    technical = all((g.tests_39, g.static_gate, g.compile_gate))", "只汇总已运行的基础门。", "把M/S当R会越级。"),
            C("    red_gaps_closed = all((g.approval_fixed, g.negation_fixed, g.timeout_equal_fixed, g.career_contract_fixed))", "四类已知红灯必须逐项关闭。", "漏任一项都会让绿色总数吞缺口。"),
            C("    reality = all((g.r_demo, g.r_jd, g.r_app))", "三类真实职业证据严格合取。", "模板或SAMPLE不能代替任何R项。"),
            C("    learning = all((g.learner_replay, g.learner_explanation))", "学习者本人能力另成门。", "参考实现可跑不等于本人掌握。"),
            C("    if not all((technical, red_gaps_closed, reality, learning)):", "任一硬项缺失就失败关闭。", "用or会允许单项绿色越权。"),
            C("        return {'decision': 'BLOCKED', 'external_actions': 0}", "返回结构化阻断并固定外部动作0。", "自动补证据会扩大授权。"),
            C("    return {'decision': 'READY_FOR_HUMAN', 'external_actions': 0}", "全绿也只到人工交接。", "写成SUBMITTED会伪造真实事件。"),
        ),
        (("合取门", "all(tuple)", "allMatch"), ("逐项结果", "named fields", "RequirementResult"), ("副作用", "external_actions=0", "no outbound port"), ("不等价", "PASS≠submit", "gate green≠external action")),
        ("将当前fresh事实代入，结果必须BLOCKED且external_actions=0；保存每个False原因", "故意令technical=true覆盖其余字段，负测应变红；恢复逐项合取并确认无外部调用"),
    ),
)


D05_QUICK = r'''# 速查卡：W09 D05 Demo与首批投递的本地准备边界

## 1. 最诚实的证据状态

```text
reference tests=39/39 M
static 8 files/0 issues + compileall exit0=S
fallback demo program=M
known technical and career probes=red/M+S
R-DEMO=R-JD=R-APP=P/N
record/upload/contact/submit=not performed
```

## 2. 三类现实证据

| 证据 | 必需观察面 | 当前 |
|---|---|---|
| R-DEMO | 学习者录制、回放、隐私、第三方访问 | P/N |
| R-JD | 当前原页、发布日、检索日、事实复核 | P/N |
| R-APP | 本人最终点击、可信时间、私密回执 | P/N |

## 3. 工程铁律

1. READY_FOR_HUMAN不是SUBMITTED。
2. 16字段职位记录不是投递回执。
3. SAMPLE、模板和Fallback永远不能升级现实证据。
4. 未知提交结果不得自动重试。
5. 首批最多5份；不足3份时保持partial，不凑数。

## 4. 当前红灯

| 红灯 | 当前证据 |
|---|---|
| 否定句仍派发 | M |
| 90秒等号后再派发 | M |
| 审批未来签发/空ID/额外scope接受 | M |
| bool confidence与bool match接受 | M |
| JD日期倒置接受 | M |
| SAMPLE绕校验、无第6条上限 | M |

## 5. 本地命令

```bash
python3 -m unittest discover -s tests -v
python3 scripts/validate_static.py
python3 demo.py
python3 .w09_review/probe_w09_gaps.py
python3 .w09_review/probe_w09_career_gaps.py
```

## 6. 导师最后追问

1. 为什么M级Demo程序不等于R-DEMO？
2. 谁能把application_result写成SUBMITTED，为什么这还不够？
3. 日期格式有效为何仍可能是红灯？
4. 第6份为什么必须在外部动作前阻断？
5. 未知提交结果为什么不能自动重试？
6. public与private证据如何分库？

## 7. 本机实测对账

| 项目 | 结果 | 等级 |
|---|---|---|
| 回归 | 39/39，f/e/s=0 | M |
| static | 8文件、四类failure=0 | S |
| compileall | exit 0 | S |
| Fallback Demo | SUCCEEDED/1/10/replay | M |
| Career负探针 | 6类缺口 | 红/M+S |
| 现实职业观察面 | 无raw | P/N |

## 8. 尚未证明与停止条件

尚未证明：真实Demo录制与访问、当前JD、真实投递、任何招聘方联系、ROS 2/Nav2/仿真/硬件、学习者独立重建。到本稿结束仍保持外部动作0；后续只有用户本人在审查材料和平台页面后，才可在本程序之外自行决定是否执行。'''
