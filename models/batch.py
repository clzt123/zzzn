"""models/batch.py"""
import uuid
from datetime import datetime
from sqlalchemy import String, Integer, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from models.base import BaseModel


class Batch(BaseModel):
    __tablename__ = "batches"
    batch_number: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    material_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("materials.id"), nullable=True)
    quantity: Mapped[int] = mapped_column(Integer, default=0)
    received_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="active")
