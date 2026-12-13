from datetime import datetime
import uuid  # Python 标准库：生成全球唯一的随机 UUID 字符串，用来做表主键 id

# 从 SQLAlchemy 导入字段类型与工具（不是创建类）：
# String/Text/Integer/DateTime 对应数据库列类型；ForeignKey 声明外键；func 调用数据库函数（如 func.now()）
from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text, func
# SQLAlchemy 2.0 现代字段写法：Mapped 给 Python/编辑器提供类型提示，mapped_column 定义数据库列规范（主键/唯一/非空等）
from sqlalchemy.orm import Mapped, mapped_column

# 导入 core/database.py 里建好的公共父类 Base，下面的 User 和 Item 继承它后就成为 ORM 数据库模型
from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String, nullable=False)
    name: Mapped[str | None] = mapped_column(String, nullable=True)
    role: Mapped[str] = mapped_column(
        Enum("USER", "ADMIN", name="user_role"),
        default="USER",
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class Item(Base):
    __tablename__ = "items"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        Enum("PENDING", "IN_PROGRESS", "COMPLETED", name="item_status"),
        default="PENDING",
        nullable=False,
    )
    priority: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())
