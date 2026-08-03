
from datetime import datetime  # 直接导入 datetime 类
from sqlalchemy import String, DateTime, Integer, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    """Declarative metadata root for the persistence adapter."""

class TaskRow(Base):
    __tablename__ = "inspection_tasks"
    task_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    # ... 其他字段
    workstation_id: Mapped[str] = mapped_column(String(80),nullable=False)
    deadline: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    priority: Mapped[str] = mapped_column(String(16),nullable=False)
    retry_limit: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False)


class TaskEventRow(Base):
    __tablename__ = "task_events"
    event_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    task_id: Mapped[str] = mapped_column(
        ForeignKey("inspection_tasks.task_id"), nullable=False, index=True
    )
    # ... 其他字段
    from_status:Mapped[str] = mapped_column(String(16), nullable=False)
    to_status:Mapped[str] = mapped_column(String(16), nullable=False)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


