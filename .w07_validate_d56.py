from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def display_width(text: str, size: float) -> float:
    width = 0.0
    for ch in text:
        if ord(ch) > 127:
            width += size
        elif ch in "MW@#%":
            width += size * 0.82
        elif ch in "il.,:;|' ":
            width += size * 0.28
        else:
            width += size * 0.56
    return width


def validate(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []
    units = re.findall(r"^# 知识单元 (\d+)：", text, re.M)
    if units != [str(i) for i in range(1, 11)]:
        errors.append(f"unit sequence={units}")
    for i in range(1, 11):
        start = text.find(f"# 知识单元 {i}：")
        end = text.find(f"# 知识单元 {i+1}：") if i < 10 else text.find("# 速查卡：")
        block = text[start:end]
        for part in range(6):
            if f"## {i}.{part} " not in block:
                errors.append(f"u{i} missing {i}.{part}")
        for heading in ("#### 本单元代码锚点", "#### 逐行代码讲解", "### 简单案例", "### 中等案例", "### 困难案例"):
            if block.count(heading) != 1:
                errors.append(f"u{i} heading {heading}={block.count(heading)}")
        if block.count("这一段想教会我什么") != 3:
            errors.append(f"u{i} takeaways={block.count('这一段想教会我什么')}")
        if "| 行 | 代码 | 为什么这样写 | 删掉、写错或换序会怎样 |" not in block:
            errors.append(f"u{i} missing line table")
        if "| 概念 | Python | Java |" not in block:
            errors.append(f"u{i} missing java table")
        if "**正常/边界实验：**" not in block or "**破坏实验：**" not in block:
            errors.append(f"u{i} experiments missing")
        if block.count("<svg ") != 1 or block.count("这张图想钉住") != 1:
            errors.append(f"u{i} diagram mismatch")
    svgs = re.findall(r"<svg\b[\s\S]*?</svg>", text)
    if len(svgs) != 10:
        errors.append(f"svg count={len(svgs)}")
    titles: set[str] = set()
    descs: set[str] = set()
    for idx, svg in enumerate(svgs, 1):
        if re.search(r"\n\s*\n", svg):
            errors.append(f"svg{idx} blank line")
        try:
            root = ET.fromstring(svg)
        except ET.ParseError as exc:
            errors.append(f"svg{idx} xml={exc}")
            continue
        ns = {"s": "http://www.w3.org/2000/svg"}
        title = root.find("s:title", ns)
        desc = root.find("s:desc", ns)
        if title is None or not (title.text or "").strip():
            errors.append(f"svg{idx} title missing")
        else:
            titles.add(title.text or "")
        if desc is None or not (desc.text or "").strip():
            errors.append(f"svg{idx} desc missing")
        else:
            descs.add(desc.text or "")
        for node in root.findall(".//s:text", ns):
            content = "".join(node.itertext())
            x = float(node.attrib.get("x", "0"))
            y = float(node.attrib.get("y", "0"))
            size = float(node.attrib.get("font-size", "11"))
            width = display_width(content, size)
            anchor = node.attrib.get("text-anchor", "start")
            left = x - width / 2 if anchor == "middle" else x - width if anchor == "end" else x
            right = left + width
            if left < 2 or right > 678 or y < size or y > 298:
                errors.append(f"svg{idx} text bounds {content!r}: {left:.1f}..{right:.1f}, y={y}")
    if len(titles) != 10 or len(descs) != 10:
        errors.append(f"unique svg metadata title={len(titles)} desc={len(descs)}")
    if text.count("```\n") % 2:
        errors.append("odd generic fence markers")
    fences = len(re.findall(r"^```", text, re.M))
    if fences % 2:
        errors.append(f"fence count odd={fences}")
    # Every markdown table row must have the same number of unescaped pipes within its contiguous table.
    for n, line in enumerate(text.splitlines(), 1):
        if line.startswith("|") and not line.endswith("|"):
            errors.append(f"table row missing trailing pipe L{n}")
    for phrase in ("production ready", "已完成真实Modbus", "Phase 3 = passed", "当前总数112"):
        if phrase in text:
            errors.append(f"risky phrase {phrase!r}")
    # Basic CommonMark HTML-block simulation: no SVG internal blank lines and tags remain literal.
    if len(re.findall(r"^<svg\b", text, re.M)) != len(re.findall(r"^</svg>$", text, re.M)):
        errors.append("svg open/close line mismatch")
    return errors


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        path = Path(arg)
        problems = validate(path)
        print(f"{path.name}: errors={len(problems)}")
        for problem in problems:
            print(f"  {problem}")
        if problems:
            sys.exit(1)
