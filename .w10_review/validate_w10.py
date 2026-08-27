from __future__ import annotations

import ast
import builtins
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from markdown_it import MarkdownIt


def fail(errors: list[str], where: str, message: str) -> None:
    errors.append(f"{where}: {message}")


def validate(path: Path) -> tuple[list[str], dict[str, object]]:
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []
    units = re.findall(r"(?m)^# 知识单元 (\d+)：", text)
    if units != [str(i) for i in range(1, 11)]:
        fail(errors, path.name, f"unit sequence={units}")
    chunks = re.split(r"(?m)(?=^# 知识单元 \d+：)", text)
    chunks = [c for c in chunks if c.startswith("# 知识单元 ")]
    for i, chunk in enumerate(chunks, 1):
        where = f"{path.name}/U{i}"
        for suffix in range(6):
            if len(re.findall(rf"(?m)^## {i}\.{suffix} ", chunk)) != 1:
                fail(errors, where, f"section {i}.{suffix} count")
        for heading in ("#### 本单元代码锚点", "#### 逐行代码讲解",
                        "### 简单案例", "### 中等案例", "### 困难案例"):
            if chunk.count(heading) != 1:
                fail(errors, where, f"{heading} count={chunk.count(heading)}")
        if chunk.count("**这一段想教会我什么**") != 3:
            fail(errors, where, "takeaway count")
        if chunk.count("这张图想钉住：") != 1:
            fail(errors, where, "diagram takeaway count")
        anchor = re.search(
            r"#### 本单元代码锚点\n\n.*?\n\n```python\n(.*?)\n```\n\n#### 逐行代码讲解",
            chunk,
            re.S,
        )
        if not anchor:
            fail(errors, where, "anchor/table adjacency")
        else:
            code = anchor.group(1)
            semantic = [line for line in code.splitlines() if line.strip()]
            try:
                tree=ast.parse(code)
                compile(code, f"{path.name}:U{i}", "exec")
            except SyntaxError as exc:
                fail(errors, where, f"anchor syntax {exc}")
                tree=None
            if tree is not None:
                funcs=[node for node in tree.body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef))]
                if len(funcs) != 1:
                    fail(errors,where,f"function count={len(funcs)}")
                else:
                    fn=funcs[0]
                    args={arg.arg for arg in fn.args.args+fn.args.kwonlyargs}
                    loaded={node.id for node in ast.walk(fn) if isinstance(node,ast.Name) and isinstance(node.ctx,ast.Load)}
                    stored={node.id for node in ast.walk(fn) if isinstance(node,ast.Name) and isinstance(node.ctx,(ast.Store,ast.Param))}
                    unused=args-loaded
                    undefined=loaded-stored-args-set(dir(builtins))
                    if unused: fail(errors,where,f"unused args={sorted(unused)}")
                    if undefined: fail(errors,where,f"undefined={sorted(undefined)}")
                    if 'record' not in loaded: fail(errors,where,'record unused')
                    if 'context' in args or 'checks' in args or any(name in {'gate_ok','runtime_raw','physical_raw','health_ok','breaker_ok'} or name.endswith('_ok') for name in args):
                        fail(errors,where,'generic or opaque argument')
            if 'all(checks)' in code or "context[" in code or 'check_d' in code:
                fail(errors,where,'legacy generic anchor')
            table = re.search(
                r"\| 行 \| 代码 \| 为什么这样写 \| 删掉、写错或换序会怎样 \|\n"
                r"\|---\|---\|---\|---\|\n(.*?)\n\n### 简单案例",
                chunk,
                re.S,
            )
            if not table:
                fail(errors, where, "line table missing")
            else:
                rows = [x for x in table.group(1).splitlines() if x.startswith("|")]
                if len(rows) != len(semantic):
                    fail(errors, where, f"semantic lines={len(semantic)} rows={len(rows)}")
                expected = [str(x) for x in range(1, len(rows) + 1)]
                actual = [x.split("|", 2)[1].strip() for x in rows]
                if actual != expected:
                    fail(errors, where, f"row numbers={actual}")
        if chunk.count("<svg ") != 1 or chunk.count("</svg>") != 1:
            fail(errors, where, "SVG count")
    svgs = re.findall(r"<svg\b.*?</svg>", text, re.S)
    if len(svgs) != 10:
        fail(errors, path.name, f"svg count={len(svgs)}")
    titles: list[str] = []
    layouts: list[str] = []
    for i, raw in enumerate(svgs, 1):
        where = f"{path.name}/SVG{i}"
        if re.search(r"\n[ \t]*\n", raw):
            fail(errors, where, "internal blank line")
        if "…" in raw or "..." in raw:
            fail(errors,where,"ellipsis")
        try:
            root = ET.fromstring(raw)
        except ET.ParseError as exc:
            fail(errors, where, f"XML {exc}")
            continue
        if root.attrib.get("viewBox") != "0 0 680 300":
            fail(errors, where, "viewBox")
        title = root.find("{http://www.w3.org/2000/svg}title")
        desc = root.find("{http://www.w3.org/2000/svg}desc")
        if title is None or not (title.text or "").strip():
            fail(errors, where, "title")
        else:
            titles.append(title.text or "")
        if desc is None or not (desc.text or "").strip():
            fail(errors, where, "desc")
        else:
            match=re.search(r"布局=(flow|state|mapping|compare|gate)",desc.text or "")
            if not match:
                fail(errors,where,"layout metadata")
            else:
                layout=match.group(1); layouts.append(layout)
                arrow_count=raw.count('marker-end=')
                if layout in {'mapping','compare'} and arrow_count != 0:
                    fail(errors,where,'false arrow')
                if layout in {'flow','state','gate'} and arrow_count == 0:
                    fail(errors,where,'missing true-direction arrow')
        for node in root.findall(".//{http://www.w3.org/2000/svg}text"):
            x = float(node.attrib.get("x", "0"))
            size = float(node.attrib.get("font-size", "11"))
            value = "".join(node.itertext())
            if value.strip().endswith(('、','与','和','或','的','为','把','到','及','→','/')):
                fail(errors,where,f"half phrase {value!r}")
            estimated = sum(size if ord(ch) > 127 else size * 0.58 for ch in value)
            anchor = node.attrib.get("text-anchor", "start")
            left = x - estimated / 2 if anchor == "middle" else x
            right = x + estimated / 2 if anchor == "middle" else x + estimated
            if left < -1 or right > 681:
                fail(errors, where, f"text bounds {value!r} [{left:.1f},{right:.1f}]")
    if len(set(titles)) != 10:
        fail(errors, path.name, "SVG titles not unique")
    if set(layouts) != {'flow','state','mapping','compare','gate'}:
        fail(errors,path.name,f"layout coverage={sorted(set(layouts))}")
    md = MarkdownIt("commonmark", {"html": True})
    rendered = md.render(text)
    if rendered.count("<svg ") != 10:
        fail(errors, path.name, f"rendered SVG={rendered.count('<svg ')}")
    for tag in ("rect", "text", "line", "path"):
        if f"&lt;{tag}" in rendered:
            fail(errors, path.name, f"escaped {tag}")
    if text.count("```python") != 10:
        fail(errors, path.name, "python fence count")
    if text.count("```bash") < 2:
        fail(errors, path.name, "bash evidence fences")
    if text.count("# 速查卡：") != 1:
        fail(errors, path.name, "quickcard")
    forbidden=('all(checks)','context[','gate_ok','runtime_raw','physical_raw','health_ok','breaker_ok')
    for token in forbidden:
        if token in text: fail(errors,path.name,f"forbidden token={token}")
    if re.search(r'(?<!Replay)\bMissionEnvelope\b',text):
        fail(errors,path.name,'reserved MissionEnvelope name')
    required=(
      'workstation_float_sequence_accepted','string_false_keeps_simulation_available',
      'invalid_event_order_accepted','unsafe_inspection_label_projected',
      'edge_bool_sequence_accepted','future_telemetry_forwarded',
      'vlm_missing_evidence_accepted','negative_threshold_accepts_low_confidence',
      'string_false_runtime_evidence_bypasses_claim_gate','truthy_strings_pass_external_gate',
      'agent_llm_vlm_api_to_cmd_vel','tutorial_auto_external_action',
      'agent_cmd_vel / agent_industrial_write / vlm_direct_control / replay_side_effect / twin_control',
    )
    for phrase in required:
        if phrase not in text: fail(errors,path.name,f"missing evidence phrase={phrase}")
    stats = {
        "bytes": len(text.encode("utf-8")),
        "lines": len(text.splitlines()),
        "units": len(units),
        "anchors": text.count("#### 本单元代码锚点"),
        "line_tables": text.count("#### 逐行代码讲解"),
        "takeaways": text.count("**这一段想教会我什么**"),
        "svgs": len(svgs),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }
    return errors, stats


def main() -> int:
    paths = [Path(value) for value in sys.argv[1:]]
    all_errors: list[str] = []
    for path in paths:
        errors, stats = validate(path)
        all_errors.extend(errors)
        print(path.name, stats)
    if all_errors:
        print("ERRORS")
        print("\n".join(all_errors))
        return 1
    print(f"ALL_GREEN files={len(paths)} units={len(paths)*10} svgs={len(paths)*10}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


