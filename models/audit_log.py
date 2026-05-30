"""models/audit_log.py — 审计日志 ORM 模型。

定义系统操作审计日志的数据表模型，记录用户操作行为以便追溯和合规。
"""

from sqlalchemy import String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from models.base import BaseModel


class AuditLog(BaseModel):
    """审计日志 ORM 模型，映射到 audit_logs 表。

    记录用户在系统中的操作行为，用于合规审计和操作追溯。

    Attributes:
        user_id: 操作用户标识（非空）。
        action: 操作类型（如 create, update, delete，非空）。
        resource: 操作资源类型（如 defect, capa，非空）。
        resource_id: 操作资源标识（可选）。
        details: 操作详情，JSONB 格式存储。
    """

    __tablename__ = "audit_logs"
    user_id: Mapped[str] = mapped_column(String(100), nullable=False)
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    resource: Mapped[str] = mapped_column(String(100), nullable=False)
    resource_id: Mapped[str | None] = mapped_column(String(200), nullable=True)
    details: Mapped[dict] = mapped_column(JSONB, default=dict)
