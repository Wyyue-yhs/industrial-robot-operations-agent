from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

from generate_w05_d05_d06_mentor import D05
from generate_w05_d06_mentor import D06


ROOT = Path("/mnt/c/Users/Administrator/.codex/visualizations/2026/08/10/019fea36-8d46-7153-a742-904d87b73cd1")

for label, units, filename in (
    ("D05", D05, "W05_D05_agent_draft.md"),
    ("D06", D06, "W05_D06_agent_draft.md"),
):
    coverage_bad = [
        (index, len(unit.code), len(unit.rows))
        for index, unit in enumerate(units, start=1)
        if len(unit.code) != len(unit.rows)
    ]
    text = ROOT.joinpath(filename).read_text(encoding="utf-8")
    svgs = re.findall(r"<svg\b.*?</svg>", text, re.DOTALL)
    xml_bad: list[str] = []
    blank_bad: list[int] = []
    bounds_bad: list[tuple[int, str, float]] = []
    for index, source in enumerate(svgs, start=1):
        try:
            root = ET.fromstring(source)
        except ET.ParseError as exc:
            xml_bad.append(f"{index}:{exc}")
            continue
        if any(not line.strip() for line in source.splitlines()[1:-1]):
            blank_bad.append(index)
        for elem in root.iter():
            tag = elem.tag.rsplit("}", 1)[-1]
            if tag == "rect":
                x = float(elem.attrib.get("x", 0))
                y = float(elem.attrib.get("y", 0))
                width = float(elem.attrib.get("width", 0))
                height = float(elem.attrib.get("height", 0))
                if x < 0 or y < 0 or x + width > 680 or y + height > 300:
                    bounds_bad.append((index, "rect", max(x + width, y + height)))
            if tag == "text":
                x = float(elem.attrib.get("x", 0))
                y = float(elem.attrib.get("y", 0))
                if not 0 <= x <= 680 or not 0 <= y <= 300:
                    bounds_bad.append((index, "text", max(x, y)))
    print(
        label,
        f"units={len(units)}",
        f"coverage_bad={coverage_bad}",
        f"svg={len(svgs)}",
        f"xml_bad={xml_bad}",
        f"blank_bad={blank_bad}",
        f"bounds_bad={bounds_bad}",
    )
