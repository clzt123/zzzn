"""models/batch.py — 批次 ORM 模型。

定义物料批次的数据表模型，关联物料主数据并记录批次数量、接收日期和状态。
"""

import uuid
from datetime import datetime
from sqlalchemy import String, Integer, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from models.base import BaseModel


class Batch(BaseModel):
    """批次 ORM 模型，映射到 batches 表。

    每个批次记录关联一个物料（materials 表外键），
    用于物料追溯和质量控制。

    Attributes:
        batch_number: 批次编号（非空，带索引）。
        material_id: 关联的物料 ID（外键引用 materials.id，可选）。
        quantity: 批次数量。
        received_date: 接收日期（可选）。
        status: 批次状态（如 active, quarantined, consumed）。
    """

    __tablename__ = "batches"
    batch_number: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    material_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("materials.id"), nullable=True)
    quantity: Mapped[int] = mapped_column(Integer, default=0)
    received_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="active")
