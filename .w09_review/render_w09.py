from __future__ import annotations

import sys
from pathlib import Path

from markdown_it import MarkdownIt


output = Path(sys.argv[1])
inputs = [Path(item) for item in sys.argv[2:]]
md = MarkdownIt("commonmark", {"html": True}).enable("table")
parts = []
for path in inputs:
    rendered = md.render(path.read_text(encoding="utf-8"))
    parts.append(f'<article data-source="{path.name}">{rendered}</article>')

html = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>W09 导师逐单元指导版渲染验收</title>
<style>
body{margin:0;background:#f5f5f3;color:#2c2c2a;font-family:"Microsoft YaHei","Noto Sans CJK SC",sans-serif;line-height:1.65}
article{box-sizing:border-box;max-width:980px;margin:24px auto;padding:42px 54px;background:white;border:1px solid #deded9;border-radius:14px}
h1{font-size:26px;border-bottom:1px solid #deded9;padding-bottom:10px}h2{font-size:21px;margin-top:30px}h3{font-size:18px}h4{font-size:16px}
table{border-collapse:collapse;width:100%;font-size:14px;margin:14px 0}th,td{border:1px solid #d8d8d2;padding:7px 9px;vertical-align:top}th{background:#f4f4ef}
pre{overflow:auto;background:#f6f8fa;padding:14px;border-radius:8px}code{font-family:Consolas,"Cascadia Mono",monospace}
blockquote{margin:14px 0;padding:8px 16px;border-left:4px solid #534ab7;background:#f6f5ff}
svg{display:block;width:100%;height:auto;margin:18px auto;border:1px solid #ecece8;border-radius:10px;background:white}
@media(max-width:760px){article{margin:0;padding:20px;border-radius:0}table{font-size:12px}}
</style></head><body>""" + "\n".join(parts) + "</body></html>"
output.write_text(html, encoding="utf-8", newline="\n")
print(f"wrote={output} bytes={output.stat().st_size} articles={len(parts)}")
