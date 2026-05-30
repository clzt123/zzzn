"""models/user.py — 用户 ORM 模型。

定义系统用户的数据表模型，包含认证信息、角色和状态。
"""

from sqlalchemy import String, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from models.base import BaseModel


class User(BaseModel):
    """用户 ORM 模型，映射到 users 表。

    Attributes:
        username: 用户名（唯一，非空）。
        hashed_password: 加密后的密码哈希。
        email: 用户邮箱（可选）。
        full_name: 用户全名（可选）。
        role: 用户角色（如 admin, viewer）。
        external_id: 外部系统标识（可选）。
        is_active: 账户是否激活。
    """

    __tablename__ = "users"
    username: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    full_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    role: Mapped[str] = mapped_column(String(50), nullable=False, default="viewer")
    external_id: Mapped[str | None] = mapped_column(String(200), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
