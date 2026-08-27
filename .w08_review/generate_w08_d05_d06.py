from __future__ import annotations

from html import escape
from pathlib import Path


OUTPUT_ROOT = Path(
    "/mnt/c/Users/Administrator/.codex/visualizations/2026/08/10/"
    "019fea36-8d46-7153-a742-904d87b73cd1"
)

COLORS = (
    ("#E6F1FB", "#185FA5", "#0C447C"),
    ("#EAF3DE", "#3B6D11", "#27500A"),
    ("#FAEEDA", "#BA7517", "#633806"),
    ("#EEEDFE", "#534AB7", "#3C3489"),
)


def xml(value: object) -> str:
    return escape(str(value), quote=True)


def svg_four(uid: str, title: str, cards: list[tuple[str, str, str]],
             risk: str, evidence: str, desc: str) -> str:
    lines = [
        '<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
        f'<title>{xml(title)}</title>',
        f'<desc>{xml(desc)}</desc>',
        f'<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{xml(title)}</text>',
    ]
    for index, (heading, line1, line2) in enumerate(cards):
        x = (40, 196, 352, 508)[index]
        width = 132
        fill, stroke, heading_color = COLORS[index]
        lines.extend([
            f'<rect x="{x}" y="44" width="{width}" height="76" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>',
            f'<text x="{x + width / 2:g}" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="{heading_color}">{xml(heading)}</text>',
            f'<text x="{x + width / 2:g}" y="86" text-anchor="middle" font-size="11" fill="{stroke}">{xml(line1)}</text>',
            f'<text x="{x + width / 2:g}" y="104" text-anchor="middle" font-size="11" fill="{stroke}">{xml(line2)}</text>',
        ])
    lines.extend([
        '<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>',
        f'<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">{xml(risk)}</text>',
        '<text x="60" y="190" font-size="11" fill="#7A5A1E">失败关闭：未经对应证据，不升级权限、状态或运行标签</text>',
        '<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>',
        f'<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">{xml(evidence)}</text>',
        f'<text x="60" y="270" font-size="11" fill="#534AB7">{xml(uid)}：平级卡片不表示能力升级关系</text>',
        '</svg>',
    ])
    return "\n".join(lines)


def svg_flow(uid: str, title: str, steps: list[tuple[str, str, str]],
             stop: str, evidence: str, desc: str) -> str:
    marker = f"{uid.lower()}a"
    lines = [
        '<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
        f'<title>{xml(title)}</title>',
        f'<desc>{xml(desc)}</desc>',
        f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/></marker></defs>',
        f'<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{xml(title)}</text>',
    ]
    for index, (heading, line1, line2) in enumerate(steps):
        x = (40, 196, 352, 508)[index]
        fill, stroke, heading_color = COLORS[index]
        lines.extend([
            f'<rect x="{x}" y="44" width="132" height="76" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>',
            f'<text x="{x + 66}" y="66" text-anchor="middle" font-size="12" font-weight="500" fill="{heading_color}">{xml(heading)}</text>',
            f'<text x="{x + 66}" y="86" text-anchor="middle" font-size="11" fill="{stroke}">{xml(line1)}</text>',
            f'<text x="{x + 66}" y="104" text-anchor="middle" font-size="11" fill="{stroke}">{xml(line2)}</text>',
        ])
        if index < 3:
            lines.append(f'<line x1="{x + 134}" y1="82" x2="{x + 152}" y2="82" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>')
    lines.extend([
        '<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>',
        f'<text x="60" y="170" font-size="12" font-weight="500" fill="#633806">{xml(stop)}</text>',
        '<text x="60" y="190" font-size="11" fill="#7A5A1E">前一道门失败时，后续副作用与缓存提交都不得发生</text>',
        '<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>',
        f'<text x="60" y="250" font-size="12" font-weight="500" fill="#3C3489">{xml(evidence)}</text>',
        f'<text x="60" y="270" font-size="11" fill="#534AB7">{xml(uid)}：箭头只表示这里真实存在的执行顺序</text>',
        '</svg>',
    ])
    return "\n".join(lines)


def svg_layers(uid: str, title: str, layers: list[tuple[str, str]],
               redline: str, desc: str) -> str:
    lines = [
        '<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
        f'<title>{xml(title)}</title>',
        f'<desc>{xml(desc)}</desc>',
        f'<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{xml(title)}</text>',
    ]
    for index, (heading, detail) in enumerate(layers):
        y = (44, 90, 136, 182)[index]
        fill, stroke, heading_color = COLORS[index]
        lines.extend([
            f'<rect x="40" y="{y}" width="600" height="36" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>',
            f'<text x="60" y="{y + 23}" font-size="12" font-weight="500" fill="{heading_color}">{xml(heading)}</text>',
            f'<text x="210" y="{y + 23}" font-size="11" fill="{stroke}">{xml(detail)}</text>',
        ])
    lines.extend([
        '<rect x="40" y="240" width="600" height="44" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>',
        f'<text x="60" y="258" font-size="12" font-weight="500" fill="#633806">{xml(redline)}</text>',
        f'<text x="60" y="276" font-size="11" fill="#7A5A1E">{xml(uid)}：分层表示职责边界，上层不能绕过下层授权</text>',
        '</svg>',
    ])
    return "\n".join(lines)


def svg_converge(uid: str, title: str, inputs: list[tuple[str, str]],
                 result: tuple[str, str], redline: str, desc: str) -> str:
    marker = f"{uid.lower()}g"
    lines = [
        '<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
        f'<title>{xml(title)}</title>',
        f'<desc>{xml(desc)}</desc>',
        f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/></marker></defs>',
        f'<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{xml(title)}</text>',
    ]
    for index, (heading, detail) in enumerate(inputs):
        x = (40, 242, 444)[index]
        fill, stroke, heading_color = COLORS[index]
        lines.extend([
            f'<rect x="{x}" y="48" width="156" height="64" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>',
            f'<text x="{x + 78}" y="72" text-anchor="middle" font-size="12" font-weight="500" fill="{heading_color}">{xml(heading)}</text>',
            f'<text x="{x + 78}" y="94" text-anchor="middle" font-size="11" fill="{stroke}">{xml(detail)}</text>',
            f'<line x1="{x + 78}" y1="114" x2="340" y2="150" stroke="#888780" stroke-width="1.5" marker-end="url(#{marker})"/>',
        ])
    lines.extend([
        '<rect x="220" y="154" width="240" height="52" rx="12" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>',
        f'<text x="340" y="177" text-anchor="middle" font-size="12" font-weight="500" fill="#3C3489">{xml(result[0])}</text>',
        f'<text x="340" y="196" text-anchor="middle" font-size="11" fill="#534AB7">{xml(result[1])}</text>',
        '<rect x="40" y="228" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>',
        f'<text x="60" y="250" font-size="12" font-weight="500" fill="#633806">{xml(redline)}</text>',
        f'<text x="60" y="270" font-size="11" fill="#7A5A1E">{xml(uid)}：所有硬项合取，缺一项就失败关闭</text>',
        '</svg>',
    ])
    return "\n".join(lines)


def render_unit(unit: dict[str, object]) -> str:
    number = int(unit["number"])
    code_rows = unit["code_rows"]
    code = "\n".join(row[0] for row in code_rows)
    line_table = [
        "| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |",
        "|---|---|---|---|",
    ]
    for index, (source, why, wrong) in enumerate(code_rows, 1):
        line_table.append(f"| {index} | `{source}` | {why} | {wrong} |")
    summaries = "\n".join(f"- {item}" for item in unit["summary"])
    java_rows = "\n".join(
        f"| {concept} | {python} | {java} |"
        for concept, python, java in unit["java"]
    )
    return f'''# 知识单元 {number}：{unit["title"]}——“{unit["plain"]}”

## {number}.0 运行验证（本机实测输出）

**实际发生了什么：** {unit["actual"]}

**证明了什么：** {unit["proves"]}

**没有证明什么：** {unit["not_proves"]}

## {number}.1 开篇点题

**本单元教什么：** {unit["teaches"]}

**递进：** {unit["progression"]}

**一句总结：** {unit["one_line"]}

{unit["svg"]}

> 这张图想钉住：{unit["pin"]}

## {number}.2 逐行拆解

#### 本单元代码锚点

> {unit["code_context"]}

```{unit["language"]}
{code}
```

#### 逐行代码讲解

{chr(10).join(line_table)}

### 简单案例

{unit["simple"]}

> **这一段想教会我什么**：{unit["simple_takeaway"]}

### 中等案例

{unit["medium"]}

> **这一段想教会我什么**：{unit["medium_takeaway"]}

### 困难案例

{unit["hard"]}

> **这一段想教会我什么**：{unit["hard_takeaway"]}

## {number}.3 知识点总结

{summaries}

## {number}.4 Java 对照表

| 概念 | Python | Java |
|---|---|---|
{java_rows}

## {number}.5 动手实验

- **正常/边界实验：** {unit["normal_experiment"]}
- **破坏实验：** {unit["break_experiment"]}

---'''


def render_doc(meta: dict[str, str], section_zero: str,
               units: list[dict[str, object]], quick_card: str) -> str:
    header = f'''# {meta["course"]} 导师逐单元指导版（Java工程背景 · 大白话 + 实测对账）

> **配套文档**：{meta["docs"]}  
> **指导方式**：证据先行；风险倒推；简单→中等→困难；逐行解释；故障教学；Java迁移  
> **学员画像**：熟悉Java工程，需要迁移到Python、Agent安全合同与ROS 2高层Action边界  
> **硬性规则**：{meta["rules"]}  
> **今日主题**：{meta["theme"]}

{section_zero}

---
'''
    return header + "\n".join(render_unit(unit) for unit in units) + "\n" + quick_card + "\n"


def d05_units() -> list[dict[str, object]]:
    return []


def d06_units() -> list[dict[str, object]]:
    return []


def main() -> None:
    raise NotImplementedError


if __name__ == "__main__":
    main()
