"""models/capa.py — 纠正与预防措施(CAPA) ORM 模型。

定义 CAPA 的数据表模型，关联缺陷记录处理方案。
"""

import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from models.base import BaseModel


class CAPA(BaseModel):
    """纠正与预防措施(CAPA) ORM 模型，映射到 capa 表。

    每个 CAPA 记录可关联一个缺陷(defects 表外键)，
    包含行动计划、状态、责任人和截止日期等信息。

    Attributes:
        capa_number: CAPA 编号（唯一，非空）。
        defect_id: 关联的缺陷 ID（外键引用 defects.id）。
        action_plan: 行动计划描述（可选）。
        status: CAPA 状态（如 open, in_progress, closed）。
        assigned_to: 责任人标识（可选）。
        due_date: 截止日期（可选）。
        closed_at: 关闭时间（可选）。
    """

    __tablename__ = "capa"
    capa_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    defect_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("defects.id"), nullable=True)
    action_plan: Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="open")
    assigned_to: Mapped[str | None] = mapped_column(String(100), nullable=True)
    due_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
