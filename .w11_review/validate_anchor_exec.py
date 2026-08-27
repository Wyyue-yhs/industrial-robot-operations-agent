from __future__ import annotations

import ast
import builtins
import inspect
from pathlib import Path
import re
import sys


def validate(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    blocks = re.findall(
        r"#### 本单元代码锚点\s+.*?```python\n(.*?)\n```\s+#### 逐行代码讲解",
        text,
        re.S,
    )
    errors: list[str] = []
    if len(blocks) != 10:
        errors.append(f"anchor_count={len(blocks)}")
    for index, code in enumerate(blocks, 1):
        try:
            tree = ast.parse(code)
            compiled = compile(tree, f"{path.name}:U{index}", "exec")
            namespace: dict[str, object] = {}
            exec(compiled, namespace)
        except Exception as exc:  # pragma: no cover - diagnostics
            errors.append(f"U{index}:compile_exec:{type(exc).__name__}:{exc}")
            continue
        funcs = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
        if len(funcs) != 1:
            errors.append(f"U{index}:functions={len(funcs)}")
            continue
        fn = funcs[0]
        params = {arg.arg for arg in (*fn.args.posonlyargs, *fn.args.args, *fn.args.kwonlyargs)}
        if "record" not in params:
            errors.append(f"U{index}:record_not_parameter")
        record_loads = [n for n in ast.walk(fn) if isinstance(n, ast.Name) and n.id == "record" and isinstance(n.ctx, ast.Load)]
        if not record_loads:
            errors.append(f"U{index}:record_unused")
        bound = set(params)
        for node in ast.walk(fn):
            if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Param)):
                bound.add(node.id)
        loads = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
        unresolved = sorted(loads - bound - set(dir(builtins)))
        if unresolved:
            errors.append(f"U{index}:unresolved={unresolved}")
        obj = namespace.get(fn.name)
        if not callable(obj) or "record" not in inspect.signature(obj).parameters:
            errors.append(f"U{index}:definition_not_callable")
    svgs = re.findall(r"<svg\b.*?</svg>", text, re.S)
    if any("…" in svg for svg in svgs):
        errors.append("svg_ellipsis")
    return errors


def main() -> int:
    bad = False
    for raw in sys.argv[1:]:
        path = Path(raw)
        errors = validate(path)
        print(f"{path.name}: anchors=10 compile_exec={'PASS' if not errors else 'FAIL'} errors={errors}")
        bad |= bool(errors)
    return int(bad)


if __name__ == "__main__":
    raise SystemExit(main())
