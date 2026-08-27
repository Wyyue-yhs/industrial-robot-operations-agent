from __future__ import annotations

from generate_w09_d05_d06 import C, U
from generate_w09_d03_d04 import write_document


D06_HEADER = r'''# W09_D06 导师逐单元指导版（Java 工程背景 · 范围冻结 + 反馈计划分账）

> **配套文档**：W09_D06 主题教程、三向迁移版、双轨英语任务卡、W09终审、参考工程与交付模板  
> **指导方式**：证据先行；双门复盘；简单→中等→困难；逐行解释；Java迁移  
> **硬性规则**：不新增功能冲刺；不创建或推送Git tag；不把计划中的反馈写成真实反馈  
> **今日主题**：P0冻结、Technical/Career双门、Evidence Ledger、反馈阈值与v0.8候选结论

## 0. 本机实测情况说明（诚实声明，先看这里）

### 0.1 证据主体与环境

```text
主体：指导者对共享W09参考副本的本地对账
环境：Ubuntu 24.04 WSL / Python 3.12.3
时间：2026-08-11T00:31:34+08:00
工作目录：w09_inputs/W09_参考代码_静态与Fallback已验证
```

`RELEASE_SCOPE_TEMPLATE`与`FEEDBACK_LOOP_TEMPLATE`存在，只证明模板准备S。当前没有真实JD反馈、招聘方反馈、面试官意见或投递回执；所有反馈示例都必须标为PLAN/SAMPLE。

### 0.2 fresh基线与红灯

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_static.py
PYTHONPYCACHEPREFIX=/tmp/w09_d05d06_pycache python3 -m compileall -q contracts.py audit.py pipeline.py career.py demo.py tests scripts
python3 demo.py
python3 .w09_review/probe_w09_gaps.py
python3 .w09_review/probe_w09_career_gaps.py
```

- 39/39、failure/error/skip=0、exit0，记M；static 8文件四类failure=0与unsafe=0，记S；compileall exit0，记S。
- Fallback Demo为M：SUCCEEDED、dispatch1、audit10、duplicate replay=true；真实ROS 2/Nav2/仿真/硬件保持P。
- 红/M：未来签发审批、空approver_id、含write_plc额外scope、bool confidence被接受；否定句仍派发；90秒等号仍重试成功。
- Career红/M+S：bool匹配分、日期倒置、SAMPLE绕校验、第6份接受，以及可信人工证明/私密回执合同缺失。
- R-DEMO、R-JD、R-APP均为P/N，真实反馈计数为0，tag_created=false，pushed=false。

### 0.3 D06 分账原则

```text
Technical Gate green != Career Gate green
template exists != record populated
feedback plan != observed feedback
SAMPLE row != real market signal
release candidate != tagged release
local advice != git tag/push
one data point != curriculum change
```

### 0.4 当前总状态

| 门 | 当前事实 | 状态 |
|---|---|---|
| 基础技术回归 | 39M + static/compile S | green subset |
| 技术完整门 | 多项动态红灯，真实ROS链P | blocked/conditional |
| Career门 | R-DEMO/R-JD/R-APP为0 | partial/P |
| 反馈记录 | 模板存在，真实反馈0 | PLAN only |
| Release/tag | 候选叙事可写；未tag未push | no external mutation |

> 当前结论：可以冻结v0.8 Fallback候选的诚实边界和Backlog，不能宣称正式发布、市场验证或课程已根据真实反馈调整。'''


D06_UNITS = (
    U(1, "范围冻结——P0关门，P1/P2进Backlog", "餐厅打烊先结账，临时想吃的新菜写到明天菜单",
      "RELEASE_SCOPE_TEMPLATE列出P0、运行证据、已知限制、out-of-scope与Backlog；当前只有模板与参考副本，没有学习者签署的冻结记录。",
      "证明范围字段设计S。", "不证明P0全部实现、红灯已关闭、学习者接受冻结或后续不会偷偷加功能。",
      "冻结不是宣布完成，而是把已实现、阻断、延期和禁止项放进不同抽屉。", "盘点P0 → 标红缺口 → P1/P2入Backlog → 冻结变更入口",
      "P0缺口仍留在P0门里；只有新需求才能延期，不能把失败项改名为P1。", "compare",
      "范围四格：实现、阻断、延期与禁止不能互换", "P0完成项、P0阻断项、P1/P2新需求和明确禁止项平级分账，不制造升级关系",
      (("DONE", "有证据P0", "M/S/R分级"), ("BLOCKER", "P0未满足", "不可下放"), ("BACKLOG", "新需求", "P1/P2"), ("FORBIDDEN", "安全红线", "永不偷加")),
      "把未关闭的P0红灯改名P1后发布", "Java对照：release scope像不可变聚合；缺陷不是feature backlog",
      "教学目标范围冻结函数（P）：纯分类，不改代码、不创建tag",
      (C("def freeze_scope(items):", "以全部候选项作为输入形成审计点。", "边写边分类会漏掉临时需求。"),
       C("    p0 = tuple(i for i in items if i.release_blocking)", "P0由release_blocking事实决定。", "按完成度改优先级会隐藏失败。"),
       C("    backlog = tuple(i for i in items if not i.release_blocking)", "非阻断新需求进入延期队列。", "把所有未完成都塞backlog会洗掉P0。"),
       C("    if any(i.failed for i in p0):", "P0失败必须显式阻断。", "继续发布会把红灯包装成限制。"),
       C("        return ScopeFreeze('BLOCKED', p0, backlog)", "保存阻断和延期的完整快照。", "只返回False无法复盘是哪项。"),
       C("    return ScopeFreeze('FROZEN', p0, backlog)", "只有P0无失败才冻结候选。", "FROZEN也不自动tag或push。")),
      (("聚合", "frozen dataclass", "record"), ("优先级", "explicit enum", "enum Priority"), ("变更入口", "pure classifier", "domain service"), ("不等价", "FROZEN≠released", "scope lock≠Git tag")),
      ("用done、failed P0和P1三个本地夹具，确认failed P0返回BLOCKED", "故意把failed P0的release_blocking改False，审计测试应变红；恢复后确认未调用git")),
    U(2, "Technical Gate逐项合取——39绿灯不能吞红探针", "体检报告不能用身高正常覆盖心电图红灯",
      "基础回归39M、static/compile S与Fallback Demo M可复现；同时存在审批、否定句、等号超时、bool confidence及Career合同红灯。真实ROS 2/Nav2链为P。",
      "证明基础技术子集可运行，以及红灯可被fresh复现。", "不证明完整安全合同、真实Action、部署无旁路、学习者独立重建或红灯已修复。",
      "把每个硬项写成命名结果，Technical Gate只接受严格all。", "基础回归 → 安全负测 → 合同边界 → 真实运行 → 学习者复现",
      "Technical Gate当前不是PASS：绿色基线与已知红灯必须同时展示。", "gate", "技术门四组硬条件：任一红灯都阻断",
      "基础回归、安全合同、真实运行和学习者证据共同进入技术门；当前只有基础子集绿",
      (("BASE", "39M+8S", "compile S"), ("SAFETY", "6类红灯", "当前未闭"), ("RUNTIME", "ROS/Nav2", "当前P"), ("TECH", "严格all", "当前BLOCKED")),
      "把tests_passed当作整个Technical Gate", "Java对照：List<RequirementResult>.allMatch，而非单一health=true",
      "目标Technical Gate（P）：逐项列出当前硬条件，不执行修复或部署",
      (C("def technical_gate(g):", "总门只消费命名证据，不猜测。", "读取散乱全局变量会让状态漂移。"),
       C("    baseline = all((g.tests_39, g.static_8, g.compile_ok, g.fallback_demo))", "基础回归与程序Demo合取。", "把M/S升级R会跨观察面。"),
       C("    approval = all((g.future_issued_rejected, g.approver_nonempty, g.scope_exact))", "审批三项fresh红灯逐项进入门。", "一个approval_ok会吞掉具体失败。"),
       C("    semantics = all((g.negation_rejected, g.timeout_equal_terminal, g.bool_confidence_rejected))", "否定语义、等号预算和严格数值类型独立成门。", "漏一项就会允许已知反例。"),
       C("    runtime = all((g.real_ros_action, g.real_nav2_or_sim))", "真实观察面单独合取。", "工具存在或Fake不能代替R。"),
       C("    learner = all((g.learner_rebuilt, g.learner_explained_failures))", "学习者能力与参考副本分开。", "导师跑通不等于学员掌握。"),
       C("    passed = all((baseline, approval, semantics, runtime, learner))", "五组硬条件必须全部为真。", "使用any或总分会掩盖红灯。"),
       C("    return GateResult('PASS' if passed else 'BLOCKED')", "返回明确技术门状态。", "BLOCKED不能被文案写成released。")),
      (("命名门", "dataclass fields", "RequirementResult"), ("合取", "all", "allMatch"), ("证据级别", "M/S/R分列", "typed evidence"), ("不等价", "39 green≠Tech PASS", "JUnit green≠runtime certified")),
      ("用当前fresh值代入，Technical Gate必须BLOCKED，并打印每个False字段", "把passed改成baseline，负测应发现红灯被吞；恢复后确认真实runtime仍P")),
    U(3, "Career Gate独立核算——技术可运行也不能生成市场事实", "驾照考试通过不等于已经找到客户、签了合同或跑完订单",
      "本轮R-DEMO、R-JD、R-APP均为0；真实招聘反馈和面试反馈也为0。模板、SAMPLE与本地register测试存在。",
      "证明Career Gate所需字段与当前空值边界。", "不证明市场需求、职位仍开放、申请已发送、材料被查看或面试反馈成立。",
      "职业证据采用现实事件计数，不从技术测试数量推导。", "R-DEMO → 当前高匹配R-JD → 3～5个R-APP → 私密反馈",
      "Career Gate当前为PARTIAL/P；0是诚实观察，不是失败，也不能填成计划数字。", "flow", "Career Gate真实链：每一步都需要新的观察面",
      "公开Demo、当前JD、真实投递与私密反馈按现实先后排列；当前四步都未发生",
      (("R-DEMO", "第三方可看", "当前0"), ("R-JD", "当前原页", "当前0"), ("R-APP", "本人点击", "当前0"), ("FEEDBACK", "真实来源", "当前0")),
      "用39项测试推导3份真实申请", "Java对照：technical aggregate与career aggregate是两个bounded context",
      "目标Career Gate（P）：只读取可信现实证据计数，不发起任何求职动作",
      (C("def career_gate(e):", "职业门只消费现实证据账本。", "混入测试结果会伪造市场事实。"),
       C("    if not e.r_demo:", "第三方可复核Demo是首个现实门。", "脚本模板不能代替公开视频。"),
       C("        return GateResult('PARTIAL', 'R-DEMO missing')", "缺Demo时保持partial。", "返回PASS会越级。"),
       C("    if e.current_high_match_jd_count < 3:", "需要足够当前岗位事实支撑小批量。", "SAMPLE数量不能计入。"),
       C("        return GateResult('PARTIAL', 'R-JD insufficient')", "岗位不足不凑数。", "自动搜索会扩大本稿授权。"),
       C("    if not 3 <= e.r_app_count <= 5:", "真实投递必须在3～5质量区间。", "0不能改写为计划3，6又超过首批上限。"),
       C("        return GateResult('PARTIAL', 'R-APP outside range')", "数量不符保留限制。", "自动投递补齐属于外部动作。"),
       C("    return GateResult('PASS', 'real observations linked')", "只有三类真实raw连通才PASS。", "PASS仍不说明收到正面反馈。")),
      (("上下文", "separate gate", "bounded context"), ("真实计数", "trusted ledger", "audited repository"), ("区间", "3 <= n <= 5", "range predicate"), ("不等价", "plan count≠R count", "target≠event")),
      ("用当前全0值运行Career Gate，必须PARTIAL且原因R-DEMO missing", "把SAMPLE count=3传成R-APP，防伪测试应变红；恢复后保持真实计数0")),
    U(4, "回归账本与证据等级——每个结论都带观察面", "同一张照片不能同时当体温计、身份证和银行回执",
      "回归、static、compile、Demo和负探针均有本轮raw；模板中的Evidence Ledger只是SAMPLE格式。",
      "证明M/S证据可按命令、环境、结果与限制记录。", "不证明R-*观察面，也不证明SAMPLE账本中的行由学习者实际填充。",
      "每个Claim必须有等级、raw路径、诚实措辞与限制，缺一项不进入发布叙事。", "Claim → Level → Raw → Honest wording → Limitation",
      "证据账本的价值不是让项目显得更绿，而是让每句强陈述都能被证伪。", "flow", "证据账本五步：从主张到限制形成可审计链",
      "主张、等级、原始记录、诚实措辞和限制按编写依赖排列；不存在自动升级",
      (("CLAIM", "一句可证伪", "避免形容词"), ("LEVEL", "M/S/R/P/N", "具体观察面"), ("RAW", "路径+时间", "保留主体"), ("LIMIT", "不能证明", "防止外推")),
      "只有passed截图，没有主体、环境和限制", "Java对照：EvidenceEntry record强制字段，不用Map随手拼",
      "教学目标EvidenceEntry（P）：结构化账本，不伪造raw路径",
      (C("def validate_evidence(entry):", "账本条目有统一校验入口。", "自由文本行难以机械审计。"),
       C("    if entry.level not in {'M', 'S', 'R-DEMO', 'R-JD', 'R-APP', 'P', 'N'}:", "证据级别使用封闭集合和具体R面。", "模糊R会掩盖缺失观察。"),
       C("        raise ValueError('unknown evidence level')", "未知级别失败关闭。", "默认为R会奖励拼写错误。"),
       C("    if entry.level.startswith('R-') and not entry.raw_path:", "真实证据必须能定位raw。", "口头宣称会冒充可复核事实。"),
       C("        raise ValueError('runtime raw required')", "缺raw时拒绝升级。", "用模板路径会制造证据。"),
       C("    if not entry.limitations.strip():", "每个结论都必须写不能证明什么。", "无边界措辞会被外推。"),
       C("        raise ValueError('limitation required')", "限制缺失时阻断发布叙事。", "自动填none会隐藏未知。"),
       C("    return entry", "返回完整不可变条目。", "修改原始对象会破坏账本历史。")),
      (("条目", "frozen dataclass", "record"), ("级别", "Enum/allowlist", "sealed enum"), ("raw", "content hash/path", "artifact checksum"), ("不等价", "SAMPLE path≠raw", "example URI≠evidence")),
      ("为39测试M、static S和R-ROS P各写一条本地账本，确认限制字段非空", "删掉R-DEMO raw_path却尝试升级，校验必须失败；恢复后不创建虚假路径")),
    U(5, "Evidence Ledger的诚实措辞与强陈述边界", "会计凭证不仅写收入，也写币种、期间和未到账部分",
      "EVIDENCE_LEDGER_SAMPLE明确写明它是格式示例，不是完成证明；其中ROS、Nav2、硬件、三份申请都保持P。",
      "证明模板已经示范诚实措辞S。", "不证明学习者保存了本轮raw、理解等级或完成任何P项。",
      "把‘做了什么’与‘在什么边界内证明’写在同一句，不使用生产级、完整、已部署等越界词。", "事实动词 → 证据等级 → 精确数量 → 限制从句",
      "‘验证39个Fallback测试’比‘完成工业机器人系统’更强，因为前者可复核。", "layers", "诚实陈述四层：动词越强，证据观察面越具体",
      "从可复核事实到明确限制分层展示；层级表达措辞组成，不表示自动升级",
      (("VERB", "verified/tested", "避免deployed"), ("COUNT", "39 deterministic", "不拼接历史"), ("LEVEL", "Fallback M", "真实链P"), ("LIMIT", "ROS/Nav2 pending", "公开明示")),
      "把Fallback tested写成production deployed", "Java对照：日志模板参数化事实，别在catch里写泛化成功",
      "教学目标诚实措辞生成器（P）：只组合已有账本，不发公开内容",
      (C("def honest_claim(entry):", "公开措辞由已校验账本生成。", "手写宣传语容易超出raw。"),
       C("    if entry.level == 'M':", "M级使用Fallback/Mock限定词。", "省略限定词会被理解为真实链。"),
       C("        prefix = 'Verified deterministic fallback behavior'", "动词与观察面匹配。", "使用deployed会制造生产事实。"),
       C("    elif entry.level == 'S':", "S级单独描述静态事实。", "写成runtime passed会混级。"),
       C("        prefix = 'Passed static source checks'", "不把语法/AST扩成行为。", "static green不证明网络旁路。"),
       C("    else:", "其他级别需要保守回退。", "对P自动生成强陈述会越级。"),
       C("        prefix = 'Pending independent validation'", "P/N明确写待验证。", "写implemented会污染CV。"),
       C("    return f'{prefix}; limitation: {entry.limitations}'", "限制与事实同句绑定。", "把限制放脚注容易被截断。")),
      (("模板化", "f-string from ledger", "MessageFormat"), ("限定词", "fallback/static", "qualifier enum"), ("限制", "same sentence", "mandatory suffix"), ("不等价", "strong verb≠strong evidence", "wording≠reality")),
      ("为M、S、P三条虚构账本生成措辞，检查每句都有观察面和limitation", "把P分支改成Implemented，文案安全测试应变红；恢复后不发布任何内容")),
    U(6, "Release Note与Backlog——限制不是隐藏区", "博物馆展签既写展品，也写复制品和缺失部件",
      "README、RELEASE_SCOPE_TEMPLATE和项目叙事列出Fallback已证与真实运行待验；当前无正式Release Note或Git tag。",
      "证明已实现/限制/Backlog三分结构S。", "不证明发布制品存在、版本号已绑定commit、tag已创建或远端已推送。",
      "Release Note只写当前证据；Backlog写未来工作；P0红灯继续写Blocker。", "Implemented → Known limitations → Blockers → P1/P2 Backlog",
      "限制公开不会削弱项目；把P藏起来或塞进Backlog才会破坏可信度。", "compare", "发布说明四栏：现在、限制、阻断与未来",
      "已实现、已知限制、当前阻断和未来需求平级陈列；不会把未来计划画成已实现链",
      (("NOW", "39M/staticS", "Fallback候选"), ("LIMIT", "真实链P", "明示边界"), ("BLOCK", "fresh红灯", "仍属P0"), ("LATER", "新需求", "P1/P2")),
      "把红灯移到Backlog后写all gates pass", "Java对照：CHANGELOG事实与issue tracker计划分离",
      "教学目标ReleaseSummary（P）：只生成本地文本，不tag、不push",
      (C("def release_summary(scope):", "由冻结范围快照生成说明。", "从当前工作区猜状态会漂移。"),
       C("    implemented = tuple(i for i in scope.p0 if i.proven)", "只列有证据的P0。", "把planned列入会越级。"),
       C("    blockers = tuple(i for i in scope.p0 if i.failed)", "P0失败保持显式。", "挪到backlog会洗掉发布门。"),
       C("    limitations = tuple(i.limit for i in implemented if i.limit)", "每个已实现项携带限制。", "只写成功会让读者外推。"),
       C("    backlog = tuple(scope.p1) + tuple(scope.p2)", "未来需求按优先级保留。", "把P0失败拼入这里会改写事实。"),
       C("    return ReleaseSummary(implemented, blockers, limitations, backlog)", "四栏一次冻结。", "函数只返回文本模型，不执行Git。")),
      (("发布事实", "ReleaseSummary", "release notes DTO"), ("阻断", "p0 failed", "release blocker"), ("未来", "P1/P2", "issue backlog"), ("不等价", "summary≠release", "CHANGELOG draft≠tag")),
      ("用当前红灯生成本地summary，确认blockers非空且真实运行仍在limitations", "故意把blockers并入backlog，结构测试应变红；恢复后确认没有Git写操作")),
    U(7, "反馈循环——Observation不是Hypothesis，计划不是反馈", "医生先记录症状，再提出诊断；不能把治疗计划倒写成病人已经改善",
      "FEEDBACK_LOOP_TEMPLATE定义Observation、Hypothesis、Decision threshold、Smallest experiment与Result；当前真实JD模式、招聘方、面试官和拒信反馈均为0。",
      "证明反馈循环结构S。", "不证明任何Observation真实发生，也不证明某技能缺口达到阈值或课程应调整。",
      "每条反馈先标来源与原话；没有真实来源时只能保存PLAN，不能进入阈值计数。", "Observation → Hypothesis → Threshold → Smallest experiment → Result",
      "真实反馈计数为0；当前只能教会记录方法，不能宣布市场已经给出结论。", "flow", "反馈五步：只有真实Observation能启动后续推理",
      "观察、假设、阈值、最小实验与结果按因果依赖排列；计划行不会倒灌成观察",
      (("OBSERVE", "原话+来源", "当前0"), ("HYPOTHESIS", "可被证伪", "不是事实"), ("THRESHOLD", "5 JD或2人", "未达到"), ("EXPERIMENT", "最小任务", "先计划")),
      "把自己计划学ROS写成招聘方反馈", "Java对照：Event、Projection与Command三类对象不能混成一个DTO",
      "目标反馈记录（P）：显式区分PLAN与OBSERVED，当前不填真实公司",
      (C("def feedback_decision(rows):", "以不可变反馈行作为输入。", "直接读自由文本笔记难以验真。"),
       C("    observed = tuple(r for r in rows if r.kind == 'OBSERVED' and r.source_raw)", "只有带来源raw的OBSERVED进入计数。", "PLAN或无raw会伪造市场信号。"),
       C("    jd_count = len({r.source_id for r in observed if r.source_type == 'CURRENT_JD'})", "同一JD只计一次。", "重复截图会夸大模式。"),
       C("    interviewer_count = len({r.source_id for r in observed if r.source_type == 'INTERVIEWER'})", "独立面试官按来源去重。", "同一人多次表述不能冒充独立反馈。"),
       C("    if jd_count >= 5 or interviewer_count >= 2:", "满足课程冻结的决策阈值。", "一条拒信不足以改主线。"),
       C("        return 'PROPOSE_SMALLEST_EXPERIMENT'", "只提议最小实验，不直接改课。", "自动重构课程会过度反应。"),
       C("    return 'KEEP_SCOPE_FROZEN'", "未达阈值保持范围冻结。", "返回NO_GAP会把未知写成否定事实。")),
      (("事件", "OBSERVED row", "domain event"), ("计划", "PLAN row", "command proposal"), ("去重", "source_id set", "distinct source key"), ("不等价", "hypothesis≠fact", "projection≠event")),
      ("用空rows与纯PLAN rows运行，结果都必须KEEP_SCOPE_FROZEN，真实反馈计数保持0", "把PLAN也加入observed，伪造5条计划后不应触发实验；负测变红后恢复")),
    U(8, "README、CV、LinkedIn、Demo与Tracker一致性", "五面镜子照同一件作品，任何一面多出一台真实机器人都是穿帮",
      "五类模板均明确Fallback M/S与ROS/Nav2/硬件P；但本轮没有导出的CV、公开LinkedIn、公开视频或真实tracker行。",
      "证明模板的目标措辞一致S。", "不证明学习者实际制品彼此一致、链接可访问、版本相同或没有遗漏隐私字段。",
      "为每个强Claim建立单一Ledger ID，所有公开材料只引用它，不各自发挥。", "Ledger Claim → 五材料投影 → 版本检查 → 人工复核",
      "一致性不是五份文案字面相同，而是证据等级、数量和限制不能互相打架。", "gate", "五材料一致门：同一Claim与限制共同投影",
      "账本主张、版本与限制共同约束五类材料；当前模板存在但真实制品未验收",
      (("LEDGER", "唯一Claim ID", "证据源"), ("PUBLIC", "README/CV", "同等级"), ("PROFILE", "LinkedIn/Demo", "同限制"), ("PRIVATE", "tracker", "不公开")),
      "README写P，LinkedIn却写已部署ROS", "Java对照：CQRS投影可有不同视图，但不能篡改源事件",
      "教学目标一致性门（P）：比较本地结构化Claim，不发布或修改平台",
      (C("def claims_consistent(ledger, artifacts):", "账本作为唯一事实源。", "从任一材料反推会放大营销措辞。"),
       C("    expected = {c.claim_id: (c.level, c.limitations) for c in ledger}", "冻结每个Claim的等级与限制。", "只比文本会漏语义漂移。"),
       C("    for artifact in artifacts:", "逐个检查材料投影。", "只抽查README会漏LinkedIn越级。"),
       C("        for claim in artifact.claims:", "逐条比较强陈述。", "按文件整体hash不能解释差异。"),
       C("            if expected.get(claim.claim_id) != (claim.level, claim.limitations):", "等级和限制必须同时一致。", "只比level会允许删限制。"),
       C("                return False", "发现一处漂移立即阻断公开候选。", "自动修平台内容超出本稿授权。"),
       C("    return True", "全量一致只表示本地语义一致。", "True仍不代表已发布或可访问。")),
      (("事实源", "ledger", "event store"), ("投影", "artifact claims", "read model"), ("语义比较", "level+limit", "value object equals"), ("不等价", "consistent≠public", "projection green≠deployment")),
      ("用五个本地虚构Artifact共享同一Claim，确认一致；不读取或修改真实平台", "让LinkedIn投影删掉ROS pending限制，检查必须False；恢复后保持platform_actions=0")),
    U(9, "Git tag/push的人类发布边界", "印章可以准备好，盖章和寄出仍是有权限的人最后决定",
      "当前任务没有运行`git tag`或`git push`，也没有检查远端发布页面；模板只提供Release gate核对项。",
      "证明可以进行只读状态建议和本地发布候选判定。", "不证明工作区干净、commit由学习者批准、tag不存在、签名正确、远端可达或发布已经完成。",
      "生成发布建议不等于执行Git写操作；任何tag/push必须由用户另行明确授权。", "只读检查 → 发布建议 → 本人审查 → 另行授权 → 才可能执行",
      "本稿的`tag_created=false`与`pushed=false`是事实，不是待自动补齐的任务。", "timeline", "发布边界时间线：建议与Git写操作之间有授权断点",
      "只读检查、建议、人工审查和另行授权按真实依赖排列；本轮在建议前后都不执行Git写入",
      (("READ", "status/log", "本轮未强求"), ("ADVISE", "候选说明", "无Git写入"), ("REVIEW", "本人审查", "当前未发生"), ("AUTHORIZE", "另行请求", "tag/push仍false")),
      "在Gate为绿后自动git tag或push", "Java对照：生成ReleaseCommand不等于CommandBus已发送",
      "目标发布建议（P）：返回只读建议对象，禁止subprocess和Git写接口",
      (C("def release_advice(gates, commit_id):", "函数只接收已知门状态和commit标识。", "内部执行Git会扩大副作用。"),
       C("    if not gates.technical_pass:", "技术门未过先阻断。", "忽略会给红灯版本打tag。"),
       C("        return Advice('DO_NOT_TAG', commit_id)", "稳定建议不修改仓库。", "自动reset或修复会破坏用户变更。"),
       C("    if not gates.career_pass:", "Career门也单独影响发布叙事。", "技术通过不能冒充市场验证。"),
       C("        return Advice('FALLBACK_CANDIDATE_ONLY', commit_id)", "允许描述候选但不执行tag。", "candidate-only不是正式release。"),
       C("    return Advice('ASK_HUMAN_FOR_SEPARATE_AUTHORIZATION', commit_id)", "全绿也只请求另行授权。", "在这里调用git tag/push属于越权。")),
      (("只读建议", "Advice value", "command proposal"), ("Git写入", "本稿无端口", "no JGit mutation"), ("授权", "separate user action", "authenticated approval"), ("不等价", "advice≠tag", "command object≠executed command")),
      ("用technical=false和career=false运行建议函数，得到DO_NOT_TAG；不运行任何Git写命令", "给函数注入Fake subprocess并断言调用0；若实现自动tag，安全测试必须变红")),
    U(10, "v0.8 Fallback候选总复盘——技术阻断、Career partial、反馈0", "期末成绩单要列每门课，不能把一门高分平均成全部及格",
      "fresh回归和Fallback Demo可复现；已知技术红灯未关闭，真实运行P，Career现实证据0，反馈0，tag/push false。",
      "证明可生成一份不矛盾的本地周复盘。", "不证明v0.8正式release、市场验证、课程变更、真实反馈或任何外部发布。",
      "总复盘同时输出Technical、Career、Feedback和Release四个状态，不计算误导性总分。", "Technical → Career → Feedback → Release Advice → Stop",
      "当前结论：Fallback候选材料可继续审查；Technical BLOCKED、Career PARTIAL、Feedback PLAN、tag/push false。", "flow", "D06收口链：四本账各自结算后停止",
      "技术门、职业门、反馈账和发布建议按复盘依赖排列；箭头不表示前一步可替代后一步",
      (("TECH", "基础绿+红灯", "BLOCKED"), ("CAREER", "R证据为0", "PARTIAL"), ("FEEDBACK", "真实观察0", "PLAN"), ("RELEASE", "候选叙事", "tag/push false")),
      "输出一个overall=true隐藏三本红账", "Java对照：四个独立Result value，不用一个boolean completed",
      "D06总复盘目标合同（P）：结构化收口且不执行外部或Git动作",
      (C("def d06_review(technical, career, feedback):", "总复盘接收三个独立门对象。", "传入overall会丢失边界。"),
       C("    feedback_state = 'OBSERVED' if feedback.real_count > 0 else 'PLAN_ONLY'", "真实反馈计数决定状态。", "模板存在不能升级OBSERVED。"),
       C("    candidate = technical.baseline_green and not technical.all_requirements_green", "区分基础候选与完整技术门。", "只看baseline会错误PASS。"),
       C("    release_state = 'FALLBACK_CANDIDATE' if candidate else 'DO_NOT_RELEASE'", "给出诚实候选叙事。", "candidate不是tagged release。"),
       C("    return {'technical': technical.state, 'career': career.state,", "保留Technical与Career原状态。", "合并成平均分会吞掉PARTIAL。"),
       C("            'feedback': feedback_state, 'release': release_state,", "反馈与发布建议另行分账。", "把PLAN_ONLY写成market-validated会造假。"),
       C("            'tag_created': False, 'pushed': False}", "明确本轮没有Git外部变更。", "改True必须有真实命令、授权和raw。")),
      (("多结果", "dict/record", "ReviewResult record"), ("候选", "FALLBACK_CANDIDATE", "release candidate"), ("反馈", "PLAN_ONLY", "planned experiment"), ("不等价", "candidate≠released", "build green≠market validated")),
      ("代入当前事实，输出Technical BLOCKED、Career PARTIAL、PLAN_ONLY、tag/push false", "故意把candidate直接映射RELEASED或把模板计入反馈，复盘测试应变红；恢复后停止工作")),
)


D06_QUICK = r'''# 速查卡：W09 D06 范围冻结、反馈记录与周复盘

## 1. 当前四本账

```text
Technical: baseline green, known red probes open, real ROS/Nav2 P -> BLOCKED/conditional
Career: R-DEMO=0, R-JD=0, R-APP=0 -> PARTIAL/P
Feedback: real observations=0 -> PLAN_ONLY
Release: local Fallback candidate wording only; tag=false; pushed=false
```

## 2. 双门不可互换

| 门 | 看什么 | 当前 |
|---|---|---|
| Technical | 回归、安全负测、真实运行、学习者复现 | BLOCKED |
| Career | R-DEMO、R-JD、3～5 R-APP | PARTIAL/P |

## 3. 反馈阈值

1. 只有带来源raw的OBSERVED进入计数。
2. 同一must-have缺口出现在至少5个当前高匹配JD，或2位独立面试官指出同一缺口，才提议最小实验。
3. 达阈值也只提议小实验，不直接改16周主线。
4. 当前真实反馈计数为0。

## 4. 证据账本最小字段

| 字段 | 要求 |
|---|---|
| Claim | 可证伪的一句话 |
| Level | M/S/R-*/P/N |
| Raw | 主体、环境、时间、路径/哈希 |
| Wording | 与观察面匹配 |
| Limitation | 同句说明不能证明什么 |

## 5. 当前P0红灯

- 审批未来签发、空approver、额外scope接受。
- 否定句仍派发。
- 90秒等号仍再次派发成功。
- bool confidence与bool match接受。
- JD日期倒置、SAMPLE绕校验、第6份接受。
- 真实ROS/Nav2/仿真/硬件与学习者复现缺失。

## 6. 导师最后追问

1. P0失败为什么不能改名P1？
2. 为什么39/39不能让Technical Gate通过？
3. 为什么Technical通过也不能推导Career通过？
4. PLAN与OBSERVED怎样机械区分？
5. 为什么一个拒信不足以改课程？
6. release advice与git tag有什么权限差异？

## 7. 本机实测对账

| 项目 | 结果 | 等级 |
|---|---|---|
| 回归 | 39/39，f/e/s=0 | M |
| static/compile | 8文件0问题；exit0 | S |
| Fallback Demo | SUCCEEDED/1/10/replay | M |
| 负探针 | 技术与Career多项红灯 | 红/M+S |
| 现实职业/反馈 | 0 | P/N |
| Git外部动作 | 未执行 | tag=false/push=false |

## 8. 尚未证明与最终停止条件

尚未证明：完整Technical Gate、R-DEMO/R-JD/R-APP、任何真实反馈、课程变更、正式release、tag或push、真实ROS 2/Nav2/仿真/硬件、学习者独立重建。本轮只交付本地导师稿和复盘方法；保存证据后停止，不把下一周P1提前拉回P0。'''


if __name__ == "__main__":
    write_document("W09_D06_agent_draft.md", D06_HEADER, D06_UNITS, D06_QUICK, 6)
