"""models/workorder.py"""
from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column
from models.base import BaseModel


class WorkOrder(BaseModel):
    __tablename__ = "work_orders"
    wo_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    product_code: Mapped[str | None] = mapped_column(String(50), nullable=True)
    quantity: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(30), default="active")
    production_line: Mapped[str | None] = mapped_column(String(100), nullable=True)
