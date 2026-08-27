from html import escape, unescape
from pathlib import Path
import re


ROOT = Path("/mnt/c/Users/Administrator/.codex/visualizations/2026/08/10/019fea36-8d46-7153-a742-904d87b73cd1")


def cells(text: str) -> int:
    return sum(1 if ord(char) < 128 else 2 for char in text)


def split_visual(text: str, limit: int = 86) -> tuple[str, str]:
    if cells(text) <= limit:
        return text, ""
    best = 0
    used = 0
    preferred = set("，；：、/→ ")
    for index, char in enumerate(text, start=1):
        used += 1 if ord(char) < 128 else 2
        if used <= limit and char in preferred:
            best = index
        if used > limit:
            if best == 0:
                best = index - 1
            break
    return text[:best].rstrip(), text[best:].lstrip()


pattern = re.compile(
    r'  <text x="60" y="171" font-size="12" font-weight="500" fill="#633806">❌ (.*?)</text>\n'
    r'  <text x="60" y="191" font-size="11" fill="#7A5A1E">失败关闭：保留原因与原始顺序，不让未知数据触发机器人任务</text>'
)

for name in ("W05_D05_agent_draft.md", "W05_D06_agent_draft.md"):
    path = ROOT / name
    text = path.read_text(encoding="utf-8")

    def replace(match: re.Match[str]) -> str:
        danger = unescape(match.group(1))
        first, second = split_visual(danger)
        if not second:
            second = "失败关闭：保留原因与原始顺序，不让未知数据触发机器人任务"
        return (
            '  <text x="60" y="171" font-size="12" font-weight="500" fill="#633806">❌ '
            + escape(first)
            + '</text>\n  <text x="60" y="191" font-size="11" fill="#7A5A1E">'
            + escape(second)
            + "</text>"
        )

    updated, count = pattern.subn(replace, text)
    if count != 10:
        raise RuntimeError(f"{name}: expected 10 warning bars, got {count}")
    path.write_text(updated, encoding="utf-8", newline="\n")
