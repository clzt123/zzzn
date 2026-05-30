"""models/inspection.py — 检验记录 ORM 模型。

定义质量检验记录的数据表模型，记录检验类型、结果及关联的缺陷和工单。
"""

import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from models.base import BaseModel


class InspectionRecord(BaseModel):
    """检验记录 ORM 模型，映射到 inspections 表。

    Attributes:
        inspection_type: 检验类型（如 AOI, SPI, FCT）。
        result: 检验结果（如 pass, fail）。
        defect_id: 关联的缺陷 ID（外键引用 defects.id，可选）。
        work_order_id: 关联的工单 ID（外键引用 work_orders.id，可选）。
        inspected_at: 检验执行时间（可选）。
        notes: 检验备注（可选）。
    """

    __tablename__ = "inspections"
    inspection_type: Mapped[str] = mapped_column(String(50), nullable=False)
    result: Mapped[str] = mapped_column(String(30), nullable=False)
    defect_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("defects.id"), nullable=True)
    work_order_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("work_orders.id"), nullable=True)
    inspected_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    notes: Mapped[str | None] = mapped_column(String(1000), nullable=True)
