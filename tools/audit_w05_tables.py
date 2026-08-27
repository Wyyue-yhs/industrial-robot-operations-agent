from pathlib import Path


ROOT = Path("/mnt/c/Users/Administrator/.codex/visualizations/2026/08/10/019fea36-8d46-7153-a742-904d87b73cd1")
for name in ("W05_D05_agent_draft.md", "W05_D06_agent_draft.md"):
    lines = ROOT.joinpath(name).read_text(encoding="utf-8").splitlines()
    groups: list[list[tuple[int, str]]] = []
    current: list[tuple[int, str]] = []
    for number, line in enumerate(lines, start=1):
        if line.startswith("|"):
            current.append((number, line))
        elif current:
            groups.append(current)
            current = []
    if current:
        groups.append(current)
    errors: list[str] = []
    for group in groups:
        expected = group[0][1].replace("&#124;", "").count("|")
        for number, line in group:
            actual = line.replace("&#124;", "").count("|")
            if actual != expected:
                errors.append(f"line {number}: expected {expected}, got {actual}")
    print(name, f"tables={len(groups)}", f"table_errors={errors}")
