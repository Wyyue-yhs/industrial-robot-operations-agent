from dataclasses import replace

from run_w09_d05_d06_final3 import C, D05_QUICK, D06_QUICK, d05, d05_header, d06, d06_header, write_document


career_code = (
    C("def career_gate(e):", "职业门只消费现实证据账本。", "混入测试结果会伪造市场事实。"),
    C("    if not e.career_contract_gaps_closed:", "bool分数、日期倒置、SAMPLE绕校验、上限与人工证明缺口必须先关闭。", "跳过会让真实计数掩盖本地登记合同红灯。"),
    C("        return GateResult('PARTIAL', 'career contract red probes open')", "Career合同红灯未闭时保持partial。", "返回PASS会把已知动态反例留在候选中。"),
    C("    if not e.r_demo:", "第三方可复核Demo是首个现实门。", "脚本模板不能代替公开视频。"),
    C("        return GateResult('PARTIAL', 'R-DEMO missing')", "缺Demo时保持partial。", "返回PASS会越级。"),
    C("    if not 12 <= e.current_jd_count <= 20:", "当前职位研究池必须在12～20条且逐条来自原页。", "SAMPLE、搜索摘要或历史链接不能计入。"),
    C("        return GateResult('PARTIAL', 'R-JD pool outside 12-20')", "研究池不足或失控都保持partial。", "自动搜索补齐会扩大本稿授权。"),
    C("    if not 3 <= e.high_match_candidate_count <= 5:", "从当前池中保留3～5个高匹配候选。", "降低60%门槛凑数会污染Career证据。"),
    C("        return GateResult('PARTIAL', 'high-match candidates outside 3-5')", "高匹配候选不达区间时停止。", "计划数量不能冒充真实候选。"),
    C("    if not 3 <= e.r_app_count <= 5:", "本人真实投递必须在3～5质量区间。", "0不能改写为计划3，6又超过首批上限。"),
    C("        return GateResult('PARTIAL', 'R-APP outside 3-5')", "投递数量不符保留限制。", "自动投递补齐属于外部动作。"),
    C("    return GateResult('PASS', 'real observations linked')", "只有三类真实raw和两级数量门连通才PASS。", "PASS仍不说明收到正面反馈。"),
)
d06[2] = replace(
    d06[2],
    progression="R-DEMO → 12～20条当前R-JD → 3～5高匹配候选 → 3～5个R-APP → 私密反馈",
    nodes=(("R-DEMO", "第三方可看", "当前0"), ("R-JD", "12～20原页", "3～5高匹配"), ("R-APP", "本人点击3～5", "当前0"), ("FEEDBACK", "真实来源", "当前0")),
    code=career_code,
)
d06_quick = D06_QUICK.replace(
    "| Career | R-DEMO、R-JD、3～5 R-APP | PARTIAL/P |",
    "| Career | R-DEMO、12～20 R-JD、3～5高匹配候选、3～5 R-APP | PARTIAL/P |",
)

write_document("W09_D05_agent_draft.md", d05_header, tuple(d05), D05_QUICK, 5)
write_document("W09_D06_agent_draft.md", d06_header, tuple(d06), d06_quick, 6)
