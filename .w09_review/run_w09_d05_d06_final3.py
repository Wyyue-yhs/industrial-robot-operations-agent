from dataclasses import replace

from generate_w09_d05_d06 import C, D05_HEADER, D05_QUICK, D05_UNITS, write_document
from generate_w09_d06 import D06_HEADER, D06_QUICK, D06_UNITS


d05_header = D05_HEADER.replace(
    "> **硬性规则**：",
    "> **学员画像**：熟悉Java工程，正在把软件交付证据迁移到Python Fallback项目与诚实求职材料  \n> **硬性规则**：",
)
d06_header = D06_HEADER.replace(
    "> **硬性规则**：",
    "> **学员画像**：熟悉Java工程，需要学习技术门、职业门、反馈事实与发布权限的独立分账  \n> **硬性规则**：",
)

d05 = list(D05_UNITS)
d05[5] = replace(
    d05[5],
    code_label="语义等价教学摘录（非源码逐字抄录）：保留decide_job真实门序并显式暴露证据边界",
)
u10_code = list(d05[9].code)
u10_code[2] = C(
    "    red_gaps_closed = all((g.approval_fixed, g.negation_fixed, g.timeout_equal_fixed, g.strict_input_types_fixed, g.career_contract_fixed))",
    "审批、否定语义、等号预算、严格数值类型与Career合同红灯必须逐项关闭。",
    "漏任一项都会让绿色总数吞掉fresh反例。",
)
d05[9] = replace(d05[9], code=tuple(u10_code))

d06 = list(D06_UNITS)
u3_code = list(d06[2].code)
u3_code[1:1] = [
    C(
        "    if not e.career_contract_gaps_closed:",
        "bool分数、日期倒置、SAMPLE绕校验、上限与人工证明缺口必须先关闭。",
        "跳过会让真实计数掩盖本地登记合同红灯。",
    ),
    C(
        "        return GateResult('PARTIAL', 'career contract red probes open')",
        "Career合同红灯未闭时保持partial。",
        "返回PASS会把已知动态反例留在发布候选中。",
    ),
]
d06[2] = replace(d06[2], code=tuple(u3_code))

write_document("W09_D05_agent_draft.md", d05_header, tuple(d05), D05_QUICK, 5)
write_document("W09_D06_agent_draft.md", d06_header, tuple(d06), D06_QUICK, 6)
