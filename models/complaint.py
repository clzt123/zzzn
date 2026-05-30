"""models/complaint.py — 客户投诉 ORM 模型。

定义客户投诉的数据表模型，关联产品和缺陷记录。
"""

import uuid
from sqlalchemy import String, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from models.base import BaseModel


class CustomerComplaint(BaseModel):
    """客户投诉 ORM 模型，映射到 customer_complaints 表。

    每个投诉可关联一个产品（products 表外键）和一个缺陷（defects 表外键）。

    Attributes:
        complaint_number: 投诉编号（非空）。
        customer: 客户名称（可选）。
        product_id: 关联的产品 ID（外键引用 products.id，可选）。
        defect_id: 关联的缺陷 ID（外键引用 defects.id，可选）。
        status: 投诉状态（如 open, in_progress, resolved）。
        description: 投诉描述（可选）。
    """

    __tablename__ = "customer_complaints"
    complaint_number: Mapped[str] = mapped_column(String(50), nullable=False)
    customer: Mapped[str | None] = mapped_column(String(200), nullable=True)
    product_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=True)
    defect_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("defects.id"), nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="open")
    description: Mapped[str | None] = mapped_column(String(2000), nullable=True)
