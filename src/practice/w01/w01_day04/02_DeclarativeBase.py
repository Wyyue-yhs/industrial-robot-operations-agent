from sqlalchemy import String, UniqueConstraint, CheckConstraint
from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.sql.ddl import CreateTable

# DeclarativeBase
# SQLAlchemy 2.0 声明式模型的基类
class Base(DeclarativeBase):
    pass


class TaskRow1(Base):
    __tablename__ = "tasks"
    # Mapped
    # 用于类型注解，表示某个字段映射为数据库列
    # mapped_column
    # 定义列的属性，例如主键、非空、长度等
    task_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    status: Mapped[str] = mapped_column(String(16), nullable=False)


class TaskRow(Base):

    __tablename__ = "tasks"
    # 定义表级约束
    __table_args__ = (
        # UniqueConstraint
        # 定义唯一约束：也就是说，不能有两行数据拥有相同的 external_id。
        UniqueConstraint("external_id", name="uq_tasks_external_id"),
        # CheckConstraint:
        # 定义检查约束，例如限制某个字段只能是指定值
        # 表示 status 字段只能是这两个值之一：
        CheckConstraint(
            "status IN ('PENDING', 'APPROVED')",
            name="ck_tasks_status",
        ),
    )
    # 5.
    # 定义字段
    task_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    external_id: Mapped[str] = mapped_column(String(80), nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False)
# 生成 PostgreSQL 的建表 SQL
def postgresql_create_sql()->str:
    return str(
        CreateTable(TaskRow.__table__).compile(
         dialect=postgresql.dialect()
        )
    )


#difficult
import unittest

try:
    from sqlalchemy import String, UniqueConstraint
    from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
except ModuleNotFoundError:
    String = UniqueConstraint = None
    DeclarativeBase = object
    Mapped = mapped_column = None


@unittest.skipIf(String is None, "SQLAlchemy 未安装：只保留静态证据")
class MetadataTest(unittest.TestCase):
    def test_named_unique_constraint_exists(self) -> None:
        class Base(DeclarativeBase):
            pass

        class TaskRow(Base):
            __tablename__ = "metadata_tasks"
            __table_args__ = (
                UniqueConstraint("external_id", name="uq_metadata_external_id"),
            )
            task_id: Mapped[str] = mapped_column(String, primary_key=True)
            external_id: Mapped[str] = mapped_column(String, nullable=False)

        names = {item.name for item in TaskRow.__table__.constraints}
        self.assertIn("uq_metadata_external_id", names)


if __name__ == "__main__":
    unittest.main(verbosity=2)