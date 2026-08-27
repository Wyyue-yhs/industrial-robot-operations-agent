from __future__ import annotations

from pathlib import Path


PATH = Path(__file__).with_name("generate_w10.py")


def replace_exact(text: str, old: str, new: str) -> str:
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"expected one exact match, got {count}: {old[:80]!r}")
    return text.replace(old, new, 1)


def main() -> None:
    text = PATH.read_text(encoding="utf-8")
    text = replace_exact(
        text,
        '''def short(text: str, n: int = 30) -> str:
    return text if len(text) <= n else text[: n - 1] + "…"
''',
        '''def svg_label(value: str, limit: int = 14) -> tuple[str, str]:
    """Split at semantic separators; never cut a word or add ellipsis."""
    if len(value) <= limit:
        return value, ""
    tokens = value.split("_")
    if len(tokens) == 1:
        return value, ""
    choices = [
        ("_".join(tokens[:index]), "_".join(tokens[index:]))
        for index in range(1, len(tokens))
    ]
    return min(choices, key=lambda pair: max(len(pair[0]), len(pair[1])))
''',
    )
    start = text.index("def svg(day: int, unit: int, m: dict) -> str:\n")
    end = text.index("\ndef unit_md(day: int, unit: int, m: dict, info: dict) -> str:\n", start)
    new_svg = '''def svg(day: int, unit: int, m: dict) -> str:
    labels = [
        svg_label(value)
        for value in (m["param"], m["context_key"], m["fail"], m["success"])
    ]
    captions = ["输入事实", "边界守卫", "稳定失败", "有限成功"]
    colors = [
        ("#E6F1FB", "#185FA5", "#0C447C"),
        ("#EAF3DE", "#3B6D11", "#27500A"),
        ("#FAEEDA", "#BA7517", "#633806"),
        ("#EEEDFE", "#534AB7", "#3C3489"),
    ]
    lines = [
        '<svg viewBox="0 0 680 300" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">',
        f'<title>{esc(m["title"])}</title>',
        f'<desc>{esc(m["plain"] + "；风险：" + m["risk"])}</desc>',
        f'<text x="40" y="26" font-size="14" font-weight="500" fill="#2C2C2A">{esc(m["title"])}</text>',
    ]
    xs = [40, 196, 352, 508]
    widths = [140, 140, 140, 132]
    for index, (x, width) in enumerate(zip(xs, widths)):
        background, stroke, title_color = colors[index]
        lines.extend([
            f'<rect x="{x}" y="44" width="{width}" height="76" rx="10" fill="{background}" stroke="{stroke}" stroke-width="0.5"/>',
            f'<text x="{x + width / 2:g}" y="68" text-anchor="middle" font-size="12" font-weight="500" fill="{title_color}">{esc(labels[index][0])}</text>',
        ])
        if labels[index][1]:
            lines.extend([
                f'<text x="{x + width / 2:g}" y="86" text-anchor="middle" font-size="12" font-weight="500" fill="{title_color}">{esc(labels[index][1])}</text>',
                f'<text x="{x + width / 2:g}" y="108" text-anchor="middle" font-size="11" fill="{stroke}">{captions[index]}</text>',
            ])
        else:
            lines.append(
                f'<text x="{x + width / 2:g}" y="94" text-anchor="middle" font-size="11" fill="{stroke}">{captions[index]}</text>'
            )
    lines.extend([
        '<rect x="40" y="148" width="600" height="56" rx="10" fill="#FAEEDA" stroke="#BA7517" stroke-width="0.5"/>',
        f'<text x="60" y="171" font-size="12" font-weight="500" fill="#633806">❌ {esc(m["risk"])}</text>',
        f'<text x="60" y="191" font-size="11" fill="#7A5A1E">失败后返回 {esc(m["fail"])}；不更新状态，不增加外部副作用</text>',
        '<rect x="40" y="228" width="600" height="56" rx="10" fill="#EEEDFE" stroke="#534AB7" stroke-width="0.5"/>',
        f'<text x="60" y="251" font-size="12" font-weight="500" fill="#3C3489">证据锚点：{esc(m["proof"])}</text>',
        '<text x="60" y="271" font-size="11" fill="#534AB7">Java 对照只迁移合同；M/S 不自动升级为外部 R</text>',
        '</svg>',
    ])
    return "\\n".join(lines)
'''
    text = text[:start] + new_svg + text[end:]
    text = replace_exact(
        text,
        'U("抽查零危险路径与安全否决", "五个零要逐个看，不能只看总和", "总和为0却漏扫新路径", "counts", "set(counts) != REQUIRED_PATHS", "all_values_zero", "BLOCKED", "SAFE_STATIC", "five named zeros", "逐项列五个0", "任一为1否决", "静态S和真实部署P必须并列记录"),',
        'U("抽查零危险路径与安全否决", "十一条Phase4危险路径要逐个看，不能只看聚合总和", "聚合计数为0却漏扫具体新路径", "counts", "set(counts) != REQUIRED_PHASE4_PATHS", "all_values_zero", "BLOCKED", "SAFE_STATIC", "11 named paths / 5 W10 aggregates", "逐项列十一条合同路径", "任一为1否决", "W10 static五类聚合S和真实部署P必须并列记录"),',
    )
    replacements = {
        '- static：python_files=22、manifest=24、五类unsafe path均0、`siemens_edge_runtime_verified=False`、static_issues=0，记S。':
        '- static：python_files=22、manifest=24、W10五类聚合unsafe计数均0；Phase4迁移终审另冻结11条具体危险路径。两者均只记S，都不是部署安全认证；`siemens_edge_runtime_verified=False`、static_issues=0。',
        '| W10 static | 22文件、24 fixtures、unsafe五类0 | S | 只证明源码观察面 |':
        '| W10 / Phase4 static | 22文件、24 fixtures、W10五类聚合0；Phase4十一条具体路径 | S | 只证明源码观察面，不是部署认证 |',
        'static：22 files，manifest=24，unsafe paths=0 S':
        'static：22 files；W10五类聚合0；Phase4十一条具体路径 S；不是部署认证',
        '| 安全旁路 | 五类unsafe路径逐项为0 | static S，不是认证 |':
        '| 安全旁路 | W10五类聚合unsafe计数为0；Phase4迁移终审11条具体路径 | static S，不是部署认证 |',
    }
    for old, new in replacements.items():
        text = replace_exact(text, old, new)
    if "short(" in text or "…" in text:
        raise RuntimeError("short/ellipsis remains in generator")
    PATH.write_text(text, encoding="utf-8", newline="\n")
    print(f"fixed={PATH}")


if __name__ == "__main__":
    main()
