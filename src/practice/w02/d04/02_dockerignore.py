

REQUIRED_IGNORES = {".git", ".venv", "__pycache__", ".env"}


def ignore_tokens(text: str) -> set[str]:
    return {
        line.strip()
        for line in text.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }


def missing_ignores(text: str) -> set[str]:
    return REQUIRED_IGNORES - ignore_tokens(text)


def validate_dockerignore(text: str) -> list[str]:
    errors = []
    missing = sorted(missing_ignores(text))
    if missing:
        errors.append(f"missing ignores: {missing}")
    forbidden = {"src", "pyproject.toml"} & ignore_tokens(text)
    if forbidden:
        errors.append(f"build inputs excluded: {sorted(forbidden)}")
    return errors

