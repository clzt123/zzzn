"""models/defect.py"""
from datetime import datetime
from sqlalchemy import String, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from models.base import BaseModel


class Defect(BaseModel):
    __tablename__ = "defects"
    defect_code: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    defect_type: Mapped[str] = mapped_column(String(50), nullable=False)
    severity: Mapped[str] = mapped_column(String(20), nullable=False, default="minor")
    station: Mapped[str | None] = mapped_column(String(100), nullable=True)
    production_line: Mapped[str | None] = mapped_column(String(100), nullable=True)
    material_batch: Mapped[str | None] = mapped_column(String(100), nullable=True)
    equipment_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    work_order_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    symptom: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="open")
    detected_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    rca_result: Mapped[str | None] = mapped_column(String, nullable=True)
