

def instruction_positions(dockerfile: str) -> dict[str, int]:
    lines = [line.strip() for line in dockerfile.splitlines()]
    result: dict[str, int] = {}
    # `enumerate(lines)`：带行号遍历——`index` 就是指令位置。
    for index, line in enumerate(lines):
        # for token in (...)`：对每行检查**六种指令前缀**。
        for token in ("FROM", "WORKDIR", "COPY", "RUN", "USER", "ENTRYPOINT"):
            if line.startswith(token) and token not in result:
                result[token] = index
    return result


def validate_instruction_order(dockerfile: str) -> list[str]:
    positions = instruction_positions(dockerfile)
    required = ("FROM", "WORKDIR", "COPY", "USER", "ENTRYPOINT")
    return [f"missing {name}" for name in required if name not in positions]


DOCKERFILE_EXAMPLE = """FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN addgroup --system app && adduser --system --ingroup app app
COPY pyproject.toml ./
COPY src ./src
USER app
EXPOSE 8000
HEALTHCHECK ... CMD ["python3", "-c", ".../health/live..."]
ENTRYPOINT ["python3", "-m", "uvicorn"]
CMD ["industrial_task_service.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
"""