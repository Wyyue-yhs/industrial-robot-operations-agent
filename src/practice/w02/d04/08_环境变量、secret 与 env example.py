SECRET_MARKERS = ("password=", "token=", "api_key=")


def suspicious_secret_lines(text: str) -> list[str]:
    return [
        line
        for line in text.splitlines()
        if any(marker in line.lower() for marker in SECRET_MARKERS)
        and "${" not in line
        # **排除占位值**——`change-me-locally` 是示例
        and "change-me" not in line.lower()
    ]



def env_example_keys(text: str) -> set[str]:
    return {
        line.split("=", 1)[0].strip()
        for line in text.splitlines()
        if "=" in line and not line.lstrip().startswith("#")
    }

def validate_env_example(text: str) -> list[str]:
    required = {"APP_PORT", "POSTGRES_DB", "POSTGRES_USER", "POSTGRES_PASSWORD"}
    missing = required - env_example_keys(text)
    errors = [f"missing env keys: {sorted(missing)}"] if missing else []
    errors.extend(f"suspicious literal: {line}" for line in suspicious_secret_lines(text))
    return errors


