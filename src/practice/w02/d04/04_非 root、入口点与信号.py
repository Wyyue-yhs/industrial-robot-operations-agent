

def has_non_root_user(dockerfile: str) -> bool:
    return any(
        line.strip().startswith("USER ")
        and line.strip() not in {"USER root", "USER 0"}
        for line in dockerfile.splitlines()
    )



import json


def entrypoint_is_exec_form(dockerfile: str) -> bool:
    for line in dockerfile.splitlines():
        stripped = line.strip()
        if stripped.startswith("ENTRYPOINT "):
            value = stripped.removeprefix("ENTRYPOINT ").strip()
            try:
                return isinstance(json.loads(value), list)
            except json.JSONDecodeError:
                return False
    return False



def validate_runtime_user(dockerfile: str) -> list[str]:
    errors = []
    if not has_non_root_user(dockerfile):
        errors.append("missing non-root USER")
    if not entrypoint_is_exec_form(dockerfile):
        errors.append("ENTRYPOINT must use JSON exec form")
    return errors



