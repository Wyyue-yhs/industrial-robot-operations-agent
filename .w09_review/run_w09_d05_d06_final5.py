from dataclasses import replace

from run_w09_d05_d06_final4 import C, D05_QUICK, d05, d05_header, d06, d06_header, d06_quick, write_document


d05_gate_code = (
    C("def d05_preflight(g, ledger: EvidenceLedger):", "总门同时消费命名Gate结果与已验证证据账本。", "只传裸布尔会丢主体、raw、等级与限制。"),
    C("    technical = all((g.tests_39.verified_as('M'), g.static_8.verified_as('S'),", "39项动态与8文件静态结果必须按各自等级验签。", "把M/S混成passed会造成观察面升级。"),
    C("                     g.compile.verified_as('S'), g.fallback_demo.verified_as('M'),", "编译和Fallback Demo分别消费S/M EvidenceEntry。", "Demo程序绿不能冒充R-DEMO。"),
    C("                     g.future_issued_rejected, g.empty_approver_rejected,", "未来签发和空审批人两个红探针逐项进入门。", "approval_fixed总开关会吞掉是哪条仍红。"),
    C("                     g.extra_scope_rejected, g.bool_confidence_rejected,", "额外write scope与bool confidence逐项关闭。", "漏任一项都会放过已知动态反例。"),
    C("                     g.negated_instruction_rejected and g.negated_dispatches == 0,", "否定句必须拒绝且副作用计数为0。", "只看异常或结果码可能已经派发。"),
    C("                     g.exact_90s_terminal and g.exact_90s_redispatches == 0))", "90秒等号必须终止且不得第二次派发。", "只看最终状态会掩盖timeout=0重发。"),
    C("    demo = ledger.require_verified('R-DEMO', checks=('learner_recorded', 'replayed_ok', 'privacy_ok', 'public_access_ok'))", "R-DEMO必须消费带raw的已验证条目和四个真实检查。", "裸r_demo=True会让模板或本地程序冒充公开视频。"),
    C("    jds = ledger.verified_entries('R-JD')", "只读取通过Schema、来源与raw校验的当前JD条目。", "SAMPLE、搜索摘要或无原页记录不能计数。"),
    C("    jd_ok = 12 <= len(jds) <= 20 and all(j.source_raw and not j.sample and j.retrieved_at >= j.jd_published_date and type(j.skill_match_percent) is int for j in jds)", "机械验证12～20原JD、双日期、SAMPLE隔离和非bool分数。", "调用方传入数量会跳过逐条证据。"),
    C("    candidates = tuple(j for j in jds if j.skill_match_percent >= 60 and j.boundaries_verified)", "从已验证JD中导出高匹配候选。", "手填候选数会绕过60%与现实边界。"),
    C("    apps = ledger.verified_entries('R-APP')", "R-APP同样只来自已验证EvidenceEntry。", "ApplicationRegister中的字符串状态不是R证据。"),
    C("    app_ok = 3 <= len(apps) <= 5 and all(a.attestation.learner_final_click and a.attestation.submitted_at and a.private_receipt_ref for a in apps)", "3～5条申请逐条要求本人最终点击、可信时间与私密回执。", "缺attestation或receipt仍计数会伪造投递。"),
    C("    career = all((g.bool_match_rejected, g.reversed_dates_rejected, g.sample_register_rejected, g.sixth_register_rejected, jd_ok, 3 <= len(candidates) <= 5, app_ok))", "Career四个fresh反例与12～20/3～5/3～5现实门显式合取。", "career_contract_fixed会吞掉未关闭项和raw。"),
    C("    learning = g.learner_replay.verified and g.learner_explanation.verified", "学习者复现与解释也消费可验证记录。", "导师运行结果不能替学员作证。"),
    C("    if not all((technical, demo, career, learning)):", "四组硬门严格all。", "使用or或总分会让一项绿色覆盖安全缺口。"),
    C("        return {'decision': 'BLOCKED', 'external_actions': 0}", "缺任一硬项时保持阻断与零外部动作。", "自动补证据会越过本稿授权。"),
    C("    return {'decision': 'READY_FOR_HUMAN', 'external_actions': 0}", "全部验证后也只到人工交接。", "返回SUBMITTED会制造外部事实。"),
)
d05[9] = replace(
    d05[9],
    teaches="让每个Technical红探针、Career合同与R级观察面都消费已验证EvidenceEntry，禁止裸布尔或总分放行。",
    progression="M/S EvidenceEntry → 六个Technical红探针 → R-DEMO四门 → 12～20 R-JD → 3～5候选/R-APP → 人工交接",
    summary="D05当前仍是BLOCKED；未来放行也必须逐条验raw、attestation与private receipt，程序始终不执行外部动作。",
    nodes=(("BASE", "M/S条目", "验raw+等级"), ("TECH", "六个反例", "逐项关闭"), ("CAREER", "R账本", "12-20/3-5/3-5"), ("DECISION", "严格all", "外部动作0")),
    risk="用approval_fixed、career_contract_fixed或裸R布尔放行",
    code_label="D05强类型总门目标合同（P）：逐项消费已验证EvidenceEntry，不执行外部动作",
    code=d05_gate_code,
)

d06_career_code = (
    C("def career_gate(ledger: EvidenceLedger):", "Career门只消费强类型、已验证账本。", "裸计数或布尔无法证明每条来源。"),
    C("    entries = ledger.validated_entries()", "先冻结已通过Schema、raw与主体校验的快照。", "从可变列表边查边用会产生TOCTOU。"),
    C("    demos = tuple(e for e in entries if e.kind is EvidenceKind.R_DEMO)", "按封闭EvidenceKind选择真实Demo。", "字符串拼写漂移会误收模板行。"),
    C("    if len(demos) != 1 or not demos[0].checks_all('learner_recorded', 'replayed_ok', 'privacy_ok', 'public_access_ok'):", "R-DEMO唯一条目必须具备录制、回放、隐私与公开访问raw。", "裸r_demo=True会跳过四个观察面。"),
    C("        return GateResult('PARTIAL', 'verified R-DEMO missing')", "Demo证据不完整时保持partial。", "脚本或本地M不能升级。"),
    C("    jds = tuple(e.payload for e in entries if e.kind is EvidenceKind.R_JD and e.source_raw and e.source_id)", "R-JD逐条要求原始来源与稳定source_id。", "搜索摘要和SAMPLE不能进入池。"),
    C("    jd_rows_ok = all(not j.sample and j.jd_published_date <= j.retrieved_at and type(j.skill_match_percent) is int for j in jds)", "机械验证SAMPLE隔离、双日期顺序与非bool整数。", "只验ISO格式会继续接受倒序和True。"),
    C("    if not (12 <= len(jds) <= 20 and jd_rows_ok):", "当前原JD池必须为12～20且每条都合格。", "只传real_jobs=12会绕过逐条校验。"),
    C("        return GateResult('PARTIAL', 'verified R-JD pool invalid')", "池数量或行合同失败均保持partial。", "自动搜索补齐会扩大权限。"),
    C("    candidates = tuple(j for j in jds if j.skill_match_percent >= 60 and j.boundaries_verified)", "只从已验证JD派生高匹配候选。", "手填candidate_count会绕过60%与现实边界。"),
    C("    if not 3 <= len(candidates) <= 5:", "高匹配候选严格3～5。", "少于3不凑数，多于5不扩大首批。"),
    C("        return GateResult('PARTIAL', 'verified candidate set outside 3-5')", "候选数量不合规时停止。", "返回PASS会污染后续申请证据。"),
    C("    apps = tuple(e for e in entries if e.kind is EvidenceKind.R_APP)", "只读取已验证R-APP条目。", "SUBMITTED字符串或register键不能计入。"),
    C("    app_rows_ok = all(a.attestation.learner_final_click and a.attestation.submitted_at and a.private_receipt_ref for a in apps)", "每条申请要求本人最终点击、可信时间和私密回执。", "缺任一字段都不是R-APP。"),
    C("    if not (3 <= len(apps) <= 5 and app_rows_ok):", "申请集合同时满足3～5上限和逐条证明。", "裸r_app_count会让伪条目凑数。"),
    C("        return GateResult('PARTIAL', 'verified R-APP set invalid')", "申请证据不足保持partial。", "自动提交补齐属于越权。"),
    C("    return GateResult('PASS', 'validated evidence ledger linked')", "只有完整强类型证据链才PASS。", "PASS仍不等于市场正反馈。"),
)
d06[2] = replace(
    d06[2],
    teaches="Career Gate消费强类型已验证EvidenceEntry，并逐条机械验证原JD、日期、类型、SAMPLE、候选、申请、attestation与私密回执。",
    summary="Career Gate当前仍为PARTIAL/P；模板、裸计数、裸布尔和SUBMITTED字符串都不能进入现实证据集合。",
    risk="用career_contract_gaps_closed、裸计数或裸R布尔放行",
    code_label="强类型Career Gate目标合同（P）：只消费已验EvidenceLedger，不执行求职动作",
    code=d06_career_code,
)

d06_feedback_code = (
    C("def d06_review(technical, career, feedback_ledger: FeedbackLedger):", "总复盘接收独立门与强类型反馈账本。", "real_count无法证明记录来源与去重。"),
    C("    trusted = tuple(r for r in feedback_ledger.validated_entries()", "只从已通过Schema与raw校验的反馈条目取数。", "直接读用户填写数量会被伪造。"),
    C("                    if r.kind is FeedbackKind.OBSERVED and r.source_raw and r.source_id)", "只有OBSERVED且同时有source_raw/source_id才可信。", "PLAN、SAMPLE或无raw条目不得升级。"),
    C("    unique = {r.source_id: r for r in trusted}", "按source_id去重独立来源。", "同一邮件复制多次会虚增反馈。"),
    C("    feedback_state = 'OBSERVED' if unique else 'PLAN_ONLY'", "去重后至少一条可信记录才标OBSERVED。", "real_count>0会让计划数字冒充事件。"),
    C("    candidate = technical.baseline_green and not technical.all_requirements_green", "区分基础候选与完整技术门。", "只看baseline会错误PASS。"),
    C("    release_state = 'FALLBACK_CANDIDATE' if candidate else 'DO_NOT_RELEASE'", "给出诚实候选叙事。", "candidate不是tagged release。"),
    C("    return {'technical': technical.state, 'career': career.state,", "保留Technical与Career原状态。", "合并平均分会吞掉PARTIAL。"),
    C("            'feedback': feedback_state, 'feedback_sources': len(unique),", "反馈状态同时返回可信独立来源数。", "只返回OBSERVED会丢证据规模。"),
    C("            'release': release_state, 'tag_created': False, 'pushed': False}", "发布建议和Git零动作同单保存。", "改True必须有另行授权与命令raw。"),
)
d06[9] = replace(
    d06[9],
    teaches="总复盘同时输出Technical、Career、经source_id去重的可信Feedback和Release状态，不读取裸real_count。",
    summary="当前结论仍是Technical BLOCKED、Career PARTIAL、Feedback PLAN_ONLY、tag/push false；OBSERVED只来自带raw和source_id的已验记录。",
    risk="用real_count>0把PLAN、重复来源或无raw记录升级OBSERVED",
    code_label="D06强类型复盘目标合同（P）：反馈先校验OBSERVED/source_raw/source_id并去重",
    code=d06_feedback_code,
)

d05_quick = D05_QUICK.replace(
    "5. 首批最多5份；不足3份时保持partial，不凑数。",
    "5. 首批最多5份；不足3份时保持partial，不凑数。\n6. R-DEMO/R-JD/R-APP必须来自已验证EvidenceEntry；R-APP逐条要求本人点击、可信时间和private receipt。",
)
d06_quick_final = d06_quick.replace(
    "1. 只有带来源raw的OBSERVED进入计数。",
    "1. 只有kind=OBSERVED且同时带source_raw与source_id的已验证记录进入计数，并按source_id去重。",
)

write_document("W09_D05_agent_draft.md", d05_header, tuple(d05), d05_quick, 5)
write_document("W09_D06_agent_draft.md", d06_header, tuple(d06), d06_quick_final, 6)
