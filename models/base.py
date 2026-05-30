"""models/base.py — SQLAlchemy ORM 基础模型模块。

本模块定义了 SQLAlchemy 的声明式基类以及通用的 Mixin 类，
包括时间戳混入(TimestampMixin)、工厂标识混入(FactoryMixin)和基础模型(BaseModel)。
所有ORM模型均继承自 BaseModel 以获得统一的 id、时间戳和工厂字段。
"""

import uuid
from datetime import datetime, timezone
from sqlalchemy import DateTime, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """SQLAlchemy 声明式基类。

    所有 ORM 模型继承自 Base 或其子类 BaseModel。
    """

    pass


class TimestampMixin:
    """时间戳混入类，为模型自动添加创建时间和更新时间字段。

    Attributes:
        created_at: 记录创建时间（自动设置为 UTC 当前时间）。
        updated_at: 记录最后更新时间（每次更新自动同步为 UTC 当前时间）。
    """

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class FactoryMixin:
    """工厂标识混入类，为模型添加多工厂隔离字段。

    Attributes:
        factory_id: 工厂标识（多租户隔离用），带索引。
    """

    factory_id: Mapped[str] = mapped_column(String(50), nullable=False, index=True)


class BaseModel(Base, TimestampMixin, FactoryMixin):
    """ORM 基础抽象模型。

    所有业务模型都应继承此类，以获得统一的：
    - 主键 id（UUID 类型，自动生成）
    - 创建时间和更新时间
    - 工厂标识

    此类为抽象类(__abstract__=True)，不会在数据库中单独建表。
    """

    __abstract__ = True
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
