from __future__ import annotations

import json
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

from markdown_it import MarkdownIt


FIXED_HEADER = ("配套文档", "指导方式", "学员画像", "硬性规则", "今日主题")
SVG_RE = re.compile(r"<svg\b.*?</svg>", re.S)
UNIT_RE = re.compile(r"^# 知识单元 (\d+)：", re.M)


def width_of(text: str, font_size: float) -> float:
    units = 0.0
    for char in text:
        units += 1.0 if unicodedata.east_asian_width(char) in {"W", "F"} else 0.56
    return units * font_size


def split_units(text: str) -> list[tuple[int, str]]:
    matches = list(UNIT_RE.finditer(text))
    result: list[tuple[int, str]] = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else text.find("# 速查卡", match.start())
        if end < 0:
            end = len(text)
        result.append((int(match.group(1)), text[match.start():end]))
    return result


def semantic_code_lines(block: str) -> int:
    lines = block.splitlines()
    return sum(1 for line in lines if line.strip() and line.strip() not in {"(", ")", "{", "}", "[", "]"})


def validate_tables(text: str) -> list[str]:
    errors: list[str] = []
    lines = text.splitlines()
    in_table = False
    expected = 0
    for index, line in enumerate(lines, 1):
        if line.startswith("|") and line.endswith("|"):
            columns = len(line.split("|")) - 2
            if not in_table:
                in_table = True
                expected = columns
            elif columns != expected:
                errors.append(f"line {index}: table columns {columns}!={expected}")
        else:
            in_table = False
            expected = 0
    return errors


def validate(path: Path) -> dict[str, object]:
    text = path.read_text(encoding="utf-8")
    units = split_units(text)
    header_missing = [item for item in FIXED_HEADER if f"> **{item}**" not in text]
    section_errors: list[str] = []
    anchor_errors: list[str] = []
    case_errors: list[str] = []
    for number, body in units:
        for suffix, title in (("0", "运行验证"), ("1", "开篇点题"), ("2", "逐行拆解"), ("3", "知识点总结"), ("4", "Java 对照表"), ("5", "动手实验")):
            if f"## {number}.{suffix} {title}" not in body:
                section_errors.append(f"U{number}:{suffix}")
        if body.count("#### 本单元代码锚点") != 1 or body.count("#### 逐行代码讲解") != 1:
            anchor_errors.append(f"U{number}:anchor headings")
        anchor = re.search(r"#### 本单元代码锚点\s+.*?(?:```|~~~)[^\n]*\n(.*?)\n(?:```|~~~)\s+#### 逐行代码讲解", body, re.S)
        if not anchor:
            anchor_errors.append(f"U{number}:anchor adjacency")
        else:
            code_count = semantic_code_lines(anchor.group(1))
            table = re.search(r"#### 逐行代码讲解\s+(.*?)(?:\n### 简单案例)", body, re.S)
            if not table or "| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |" not in table.group(1):
                anchor_errors.append(f"U{number}:line table")
            else:
                row_labels = re.findall(r"^\|\s*(\d+)(?:[-～](\d+))?\s*\|", table.group(1), re.M)
                covered_lines = sum((int(end) if end else int(start)) - int(start) + 1 for start, end in row_labels)
                if covered_lines != code_count:
                    anchor_errors.append(f"U{number}:coverage {covered_lines}/{code_count}")
        for label in ("简单案例", "中等案例", "困难案例"):
            if body.count(f"### {label}") != 1:
                case_errors.append(f"U{number}:{label}")
        if body.count("**这一段想教会我什么**") != 3:
            case_errors.append(f"U{number}:takeaways={body.count('**这一段想教会我什么**')}")
        if "| 概念 | Python | Java |" not in body:
            case_errors.append(f"U{number}:java table")
        if "**正常/边界实验：**" not in body or "**破坏实验：**" not in body:
            case_errors.append(f"U{number}:experiments")

    svgs = SVG_RE.findall(text)
    svg_xml_errors: list[str] = []
    svg_metadata_errors: list[str] = []
    geometry_bounds: list[str] = []
    text_overflows: list[str] = []
    text_collisions: list[str] = []
    descs: list[str] = []
    blank_lines = 0
    for index, raw in enumerate(svgs, 1):
        blank_lines += sum(1 for line in raw.splitlines()[1:-1] if not line.strip())
        try:
            root = ET.fromstring(raw)
        except ET.ParseError as exc:
            svg_xml_errors.append(f"svg{index}:{exc}")
            continue
        children = list(root)
        title_nodes = [node for node in children if node.tag.endswith("title")]
        desc_nodes = [node for node in children if node.tag.endswith("desc")]
        if len(title_nodes) != 1 or len(desc_nodes) != 1:
            svg_metadata_errors.append(f"svg{index}:title={len(title_nodes)},desc={len(desc_nodes)}")
        elif desc_nodes[0].text:
            descs.append(desc_nodes[0].text)
        seen_text: set[tuple[str, str]] = set()
        for node in root.iter():
            tag = node.tag.rsplit("}", 1)[-1]
            if tag == "rect":
                x = float(node.attrib.get("x", 0)); y = float(node.attrib.get("y", 0))
                w = float(node.attrib.get("width", 0)); h = float(node.attrib.get("height", 0))
                if x < 0 or y < 0 or x + w > 680 or y + h > 300:
                    geometry_bounds.append(f"svg{index}:rect")
            if tag == "text":
                x = float(node.attrib.get("x", 0)); y = float(node.attrib.get("y", 0))
                key = (node.attrib.get("x", ""), node.attrib.get("y", ""))
                if key in seen_text:
                    text_collisions.append(f"svg{index}:text@{key}")
                seen_text.add(key)
                content = "".join(node.itertext())
                font = float(node.attrib.get("font-size", 11))
                width = width_of(content, font)
                left = x - width / 2 if node.attrib.get("text-anchor") == "middle" else x
                if left < 8 or left + width > 672 or y < 0 or y > 300:
                    text_overflows.append(f"svg{index}:{content[:20]}")

    html = MarkdownIt("commonmark", {"html": True}).render(text)
    markdown_svg_count = len(re.findall(r"<svg\b", html))
    escaped_svg_children = len(re.findall(r"&lt;(?:rect|text|line|path)\b", html))
    duplicate_descs = sorted({desc for desc in descs if descs.count(desc) > 1})
    result = {
        "file": str(path),
        "bytes": path.stat().st_size,
        "lines": text.count("\n") + 1,
        "units": [number for number, _ in units],
        "header_missing": header_missing,
        "section_errors": section_errors,
        "anchor_errors": anchor_errors,
        "case_errors": case_errors,
        "table_errors": validate_tables(text),
        "replacement_chars": text.count("\ufffd"),
        "fence_lines": sum(1 for line in text.splitlines() if line.startswith(("```", "~~~"))),
        "svgs": len(svgs),
        "svg_xml_errors": svg_xml_errors,
        "svg_blank_lines": blank_lines,
        "svg_metadata_errors": svg_metadata_errors,
        "geometry_bounds": geometry_bounds,
        "text_overflows": text_overflows,
        "text_collisions": text_collisions,
        "duplicate_descs": duplicate_descs,
        "markdown_svg_count": markdown_svg_count,
        "escaped_svg_children": escaped_svg_children,
        "quick_card": "# 速查卡" in text,
    }
    return result


def is_bad(result: dict[str, object]) -> bool:
    lists = ("header_missing", "section_errors", "anchor_errors", "case_errors", "table_errors", "svg_xml_errors", "svg_metadata_errors", "geometry_bounds", "text_overflows", "text_collisions", "duplicate_descs")
    return (
        result["units"] != list(range(1, 11))
        or any(result[name] for name in lists)
        or result["replacement_chars"] != 0
        or result["fence_lines"] % 2 != 0
        or result["svgs"] != 10
        or result["svg_blank_lines"] != 0
        or result["markdown_svg_count"] != 10
        or result["escaped_svg_children"] != 0
        or not result["quick_card"]
    )


results = [validate(Path(argument)) for argument in sys.argv[1:]]
for result in results:
    print(json.dumps(result, ensure_ascii=False))
raise SystemExit(1 if any(is_bad(result) for result in results) else 0)
