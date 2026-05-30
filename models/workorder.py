"""models/workorder.py — 工单 ORM 模型。

定义生产工单的数据表模型，记录工单编号、产品编码、数量和状态信息。
"""

from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column
from models.base import BaseModel


class WorkOrder(BaseModel):
    """工单 ORM 模型，映射到 work_orders 表。

    Attributes:
        wo_number: 工单编号（唯一，非空），带索引。
        product_code: 产品编码（可选）。
        quantity: 生产数量。
        status: 工单状态（如 active, completed）。
        production_line: 生产线（可选）。
    """

    __tablename__ = "work_orders"
    wo_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    product_code: Mapped[str | None] = mapped_column(String(50), nullable=True)
    quantity: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(30), default="active")
    production_line: Mapped[str | None] = mapped_column(String(100), nullable=True)
