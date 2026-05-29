"""models/equipment.py"""
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from models.base import BaseModel


class Equipment(BaseModel):
    __tablename__ = "equipment"
    equipment_code: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    equipment_type: Mapped[str] = mapped_column(String(50), nullable=False)
    station: Mapped[str | None] = mapped_column(String(100), nullable=True)
    production_line: Mapped[str | None] = mapped_column(String(100), nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="active")
    last_calibration: Mapped[str | None] = mapped_column(String(50), nullable=True)
