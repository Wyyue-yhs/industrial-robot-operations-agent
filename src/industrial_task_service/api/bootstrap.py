"""API 组合根：只在这里装配具体基础设施。"""

from datetime import datetime, timezone
from pathlib import Path

from industrial_task_service.api.app import create_app
from industrial_task_service.application import TaskService
from industrial_task_service.file_repository import JsonStateRepository
from industrial_task_service.http_adapter import TaskHttpAdapter
from industrial_task_service.health import DatabaseUrlTcpProbe, HealthService


PROJECT_ROOT = Path(__file__).resolve().parents[3]
STATE_FILE = PROJECT_ROOT / ".local" / "week02-task-state.json"

repository = JsonStateRepository(STATE_FILE)
application = TaskService(repository)
adapter = TaskHttpAdapter(
    application,
    clock=lambda: datetime.now(timezone.utc),
)

app = create_app(adapter, HealthService(DatabaseUrlTcpProbe()))