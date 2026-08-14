# -*- coding: utf-8 -*-
"""
scripts/quality_gate.py — AST 标准库质量门禁（W02-D05）

功能（教程 5.2）：
- AST 解析 src/ 和 scripts/
- 报告语法错误
- 报告 (仍未实现) / 占位异常
- 报告只有 pass 的 except
- 报告疑似硬编码 password/token/api_key
- 统计同步与异步测试
- 少于 25 项或异步少于 5 项时退出 1

填空骨架：关关键逻辑用 raise 占位异常("填空 N：...") 保证语法完整，
文件语法完整、可直接 import。按「实现顺序路线图」自底向上填。
"""
import ast
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class SourceIssue:
    """一条源码问题：位置 + 分类 + 消息（冻结 = 静态事实，不可变）。"""

    path: str
    line: int
    code: str
    message: str


@dataclass(frozen=True)
class GateReport:
    """门禁汇总：发现 + 测试统计，passed() 判定是否放行。"""

    findings: tuple[SourceIssue, ...] = ()
    tests: int = 0
    async_tests: int = 0
    minimum_tests: int = 25
    minimum_async: int = 5

    def passed(self) -> bool:
        # [填空 1] 三条件全部满足才 True：
        #   ① findings 为空
        #   ② tests >= minimum_tests
        #   ③ async_tests >= minimum_async
        # 实测金矿：findings 非空 → passed=False（哪怕数量达标，红线代码也不放行）
        if not self.findings and self.tests >= self.minimum_tests and self.async_tests >= self.minimum_async:
            return True
        return False


PLACEHOLDER_TOKENS = ("TO" + "DO", "FIX" + "ME", "Not" + "ImplementedError")

# [填空 4] 疑似硬编码 secret 的正则（模块级，供 scan_sources 复用）
# 判定要点（教程单元 8）：敏感名(password|token|api_key) = 常量字符串，单行，
# 排除 replace-me/example/dummy；os.environ["PASSWORD"] 不是 literal，不算。
# 提示：可用 re.compile + re.IGNORECASE 或内联 (?i)；字符串值部分用 [^'\",\r\n]+
# [填空 4] 把 None 替换成你的 re.compile(...)
SECRET_PATTERN = re.compile(
    r"(?i)(password|token|api_key)\s*=\s*['\"]"
    r"(?!replace-me|example|dummy)[^'\",\r\n]+"
)

def python_files(paths: Iterable[Path]) -> tuple[Path, ...]:
    """收集 .py 文件：文件直接收，目录递归收（rglob），去重后排序。"""
    discovered: list[Path] = []
    for path in paths:
        if path.is_file() and path.suffix == ".py":
            discovered.append(path)
        elif path.is_dir():
            # [填空 2] 目录递归收集所有 *.py 并追加到 discovered
            discovered.extend(path.rglob("*.py"))
    return tuple(sorted(set(discovered)))


def test_inventory(paths: Iterable[Path]) -> tuple[int, int]:
    """统计 (同步测试数, 异步测试数)：ast 遍历所有 .py，名字以 test_ 开头。"""
    synchronous = 0
    asynchronous = 0
    for path in python_files(paths):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.AsyncFunctionDef) and node.name.startswith("test_"):
                asynchronous += 1
            elif isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                # [填空 3] 同步测试计数 +1
                synchronous += 1
    return synchronous, asynchronous


def scan_sources(paths: Iterable[Path]) -> tuple[SourceIssue, ...]:
    """源码扫描：语法错误 / placeholder / secret / 空 except → SourceIssue 列表。"""
    issues: list[SourceIssue] = []
    for path in python_files(paths):
        text = path.read_text(encoding="utf-8")
        try:
            tree = ast.parse(text, filename=str(path))
        except SyntaxError as exc:
            # [填空 5] 语法错误文件：追加 SourceIssue(path, exc.lineno or 0,
            #          "SYNTAX", exc.msg)，然后 continue 跳过该文件后续扫描
            # 注意：有语法错误的文件 = 编译不过，必须先报出来
            issues.append(SourceIssue(str(path), exc.lineno or 0,"SYNTAX", exc.msg))
            continue
        for line_number, line in enumerate(text.splitlines(), start=1):
            if any(token in line for token in PLACEHOLDER_TOKENS):
                issues.append(
                    SourceIssue(
                        str(path), line_number, "PLACEHOLDER", "unfinished placeholder"
                    )
                )
            if SECRET_PATTERN is not None and SECRET_PATTERN.search(line):
                # [填空 6] secret 命中 → 追加 SourceIssue(..., "SECRET",
                #          "possible hard-coded secret")
                issues.append(
                    SourceIssue(
                        str(path), line_number, "SECRET", "possible hard-coded secret"
                    )
                )
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.ExceptHandler)
                and len(node.body) == 1
                and isinstance(node.body[0], ast.Pass)
            ):
                # [填空 7] 空 except（body 只有 pass = 吞异常）→ 追加
                #          SourceIssue(..., "EXCEPT_PASS", "exception is silently swallowed")
                issues.append(
                    SourceIssue(
                        str(path), node.lineno, "EXCEPT_PASS", "exception is silently swallowed"
                    )
                )
    return tuple(issues)


def run_quality_gate(root: Path, minimum_tests: int = 25) -> tuple[str, ...]:
    """门禁主流程：扫源码 + 数测试 → failures 列表（空 = 通过）。"""
    source_issues = scan_sources((root / "src" / "industrial_task_service", root / "scripts"))
    sync_tests, async_tests = test_inventory((root / "tests",))
    failures: list[str] = [
        f"{issue.code}:{issue.path}:{issue.line}:{issue.message}"
        for issue in source_issues
    ]
    total = sync_tests + async_tests
    if total < minimum_tests:
        failures.append(
            f"TEST_COUNT: expected at least {minimum_tests}, found {total}"
        )
    if async_tests < 5:
        # [填空 8] 异步测试不足 5 → 追加失败，格式参考上面的 TEST_COUNT(填空 8：异步测试数量门槛
        failures.append(
            f"ASYNC_TEST_COUNT: expected at least 5, found {async_tests}"
        )
    return tuple(failures)


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parents[1]
    failures = run_quality_gate(project_root)
    for failure in failures:
        print(f"FAIL: {failure}")
    sync_count, async_count = test_inventory((project_root / "tests",))
    print(f"sync_tests={sync_count}")
    print(f"async_tests={async_count}")
    print(f"quality_gate_failures={len(failures)}")
    # [填空 9] 退出码：有 failures → 退出 1；无 → 退出 0（CI 靠它判红绿）
    raise SystemExit(1 if failures else 0)

