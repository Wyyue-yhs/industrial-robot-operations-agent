import re
from pathlib import Path

from markdown_it import MarkdownIt


ROOT = Path("/mnt/c/Users/Administrator/.codex/visualizations/2026/08/10/019fea36-8d46-7153-a742-904d87b73cd1")
parser = MarkdownIt("commonmark", {"html": True})
for name in ("W05_D05_agent_draft.md", "W05_D06_agent_draft.md"):
    text = ROOT.joinpath(name).read_text(encoding="utf-8")
    rendered = parser.render(text)
    svg_blocks = re.findall(r"<svg\b.*?</svg>", rendered, re.DOTALL)
    empty = [
        index
        for index, block in enumerate(svg_blocks, start=1)
        if "<rect " not in block or "<text " not in block
    ]
    escaped = len(re.findall(r"&lt;(?:rect|text|line|path)\b", rendered))
    print(
        name,
        f"source_svg={text.count('<svg ')}",
        f"html_svg={len(svg_blocks)}",
        f"empty_svg={empty}",
        f"escaped_svg_tags={escaped}",
    )
