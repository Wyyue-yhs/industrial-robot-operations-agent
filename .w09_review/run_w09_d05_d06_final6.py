from dataclasses import replace

from run_w09_d05_d06_final5 import C, d05, d05_header, d05_quick, d06, d06_header, d06_quick_final, write_document


d05_code = list(d05[9].code)
d05_code[3] = C(
    "                     g.future_issued.verified_rejection(), g.empty_approver.verified_rejection(),",
    "未来签发和空审批人分别消费带raw的ProbeResult。",
    "裸布尔或approval_fixed总开关会丢失反例输入与副作用记录。",
)
d05_code[4] = C(
    "                     g.extra_scope.verified_rejection(), g.bool_confidence.verified_rejection(),",
    "额外write scope与bool confidence分别验签拒绝结果。",
    "手填True会让未运行探针冒充已关闭。",
)
d05_code[5] = C(
    "                     g.negated_instruction.verified_rejection() and g.negated_instruction.side_effects == 0,",
    "否定句必须有已验证拒绝raw且副作用计数为0。",
    "只看结果码可能已经派发。",
)
d05_code[6] = C(
    "                     g.exact_90s.verified_terminal() and g.exact_90s.redispatches == 0))",
    "90秒等号消费已验证终止结果并要求零重派发。",
    "只看最终状态会掩盖timeout=0第二次调用。",
)
d05_code[13] = C(
    "    career = all((g.bool_match.verified_rejection(), g.reversed_dates.verified_rejection(), g.sample_register.verified_rejection(), g.sixth_register.verified_rejection(), jd_ok, 3 <= len(candidates) <= 5, app_ok))",
    "Career四个fresh ProbeResult与12～20/3～5/3～5现实门显式合取。",
    "裸布尔或career_contract_fixed会吞掉输入raw、调用计数与未关闭项。",
)
d05[9] = replace(d05[9], code=tuple(d05_code))

d06_feedback_decision_code = (
    C("def feedback_decision(ledger: FeedbackLedger):", "反馈决策只消费强类型账本。", "直接接rows会绕过Schema和raw校验。"),
    C("    observed = tuple(r for r in ledger.validated_entries()", "先冻结已验证反馈快照。", "对可变列表边查边计会重复或漂移。"),
    C("                     if r.kind is FeedbackKind.OBSERVED and r.source_raw and r.source_id)", "OBSERVED、source_raw、source_id三门严格合取。", "缺source_id的行会被空键误计为独立来源。"),
    C("    jd_sources = {r.source_id for r in observed if r.source_type is SourceType.CURRENT_JD}", "当前JD按稳定source_id去重。", "重复截图会夸大市场模式。"),
    C("    interviewer_sources = {r.source_id for r in observed if r.source_type is SourceType.INTERVIEWER}", "独立面试官同样按source_id去重。", "同一人多次表述不能冒充两位。"),
    C("    if len(jd_sources) >= 5 or len(interviewer_sources) >= 2:", "只有5个独立当前JD或2位独立面试官达到阈值。", "一个来源的重复记录不足以改主线。"),
    C("        return 'PROPOSE_SMALLEST_EXPERIMENT'", "达阈值也只提议最小实验。", "直接改课程会过度反应。"),
    C("    return 'KEEP_SCOPE_FROZEN'", "未达阈值保持范围冻结。", "返回NO_GAP会把未知写成否定事实。"),
)
d06[6] = replace(
    d06[6],
    teaches="每条反馈先通过强类型账本校验；只有OBSERVED、source_raw与source_id齐全并去重后，才进入5个JD或2位面试官阈值。",
    summary="真实反馈计数为0；PLAN、无raw、无source_id或重复来源都不能升级OBSERVED或触发课程实验。",
    code_label="强类型反馈决策目标合同（P）：validated_entries后按source_id去重",
    code=d06_feedback_decision_code,
)

write_document("W09_D05_agent_draft.md", d05_header, tuple(d05), d05_quick, 5)
write_document("W09_D06_agent_draft.md", d06_header, tuple(d06), d06_quick_final, 6)
