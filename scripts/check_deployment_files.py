#!/usr/bin/env python3
"""W02-D04 ?????????"""

from pathlib import Path


REQUIRED_TOKENS = {
    "Dockerfile": (
        "FROM python:3.12-slim",
        "USER app",
        "HEALTHCHECK",
        'ENTRYPOINT ["python", "-m", "uvicorn"]',
    ),
    "compose.yaml": (
        "services:",
        "api:",
        "db:",
        "condition: service_healthy",
        "pg_isready",
        "healthcheck:",
        "DATABASE_URL:",
        "init: true",
        "stop_grace_period:",
    ),
    ".env.example": (
        "POSTGRES_DB=",
        "POSTGRES_USER=",
        "POSTGRES_PASSWORD=",
        "APP_PORT=",
    ),
    ".dockerignore": (".git", ".venv", "__pycache__", ".env"),
}


def validate_deployment_files(root: Path) -> tuple[str, ...]:
    issues: list[str] = []
    for relative_path, tokens in REQUIRED_TOKENS.items():
        path = root / relative_path
        if not path.is_file():
            issues.append(f"missing file: {relative_path}")
            continue
        text = path.read_text(encoding="utf-8")
        for token in tokens:
            if token not in text:
                issues.append(f"{relative_path}: missing token {token!r}")

    compose = root / "compose.yaml"
    if compose.is_file():
        text = compose.read_text(encoding="utf-8")
        if "POSTGRES_PASSWORD: postgres" in text:
            issues.append("compose.yaml: literal database password is forbidden")
        if "network_mode: host" in text:
            issues.append("compose.yaml: host network is forbidden for this lab")
    if (root / ".env").is_file():
        issues.append(".env must not be part of the submitted evidence")
    return tuple(issues)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    failures = validate_deployment_files(root)
    for failure in failures:
        print(f"FAIL: {failure}")
    print(f"deployment_static_issues={len(failures)}")
    raise SystemExit(1 if failures else 0)
