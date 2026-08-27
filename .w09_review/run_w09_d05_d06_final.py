from generate_w09_d03_d04 import write_document
from generate_w09_d05_d06 import D05_HEADER, D05_QUICK, D05_UNITS
from generate_w09_d06 import D06_HEADER, D06_QUICK, D06_UNITS


d05_header = D05_HEADER.replace(
    "> **硬性规则**：",
    "> **学员画像**：熟悉Java工程，正在把软件交付证据迁移到Python Fallback项目与诚实求职材料  \n> **硬性规则**：",
)
d06_header = D06_HEADER.replace(
    "> **硬性规则**：",
    "> **学员画像**：熟悉Java工程，需要学习技术门、职业门、反馈事实与发布权限的独立分账  \n> **硬性规则**：",
)

write_document("W09_D05_agent_draft.md", d05_header, D05_UNITS, D05_QUICK, 5)
write_document("W09_D06_agent_draft.md", d06_header, D06_UNITS, D06_QUICK, 6)
