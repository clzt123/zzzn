"""models/complaint.py"""
import uuid
from sqlalchemy import String, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from models.base import BaseModel


class CustomerComplaint(BaseModel):
    __tablename__ = "customer_complaints"
    complaint_number: Mapped[str] = mapped_column(String(50), nullable=False)
    customer: Mapped[str | None] = mapped_column(String(200), nullable=True)
    product_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=True)
    defect_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("defects.id"), nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="open")
    description: Mapped[str | None] = mapped_column(String(2000), nullable=True)
