"""models/fmea.py"""
from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column
from models.base import BaseModel


class FMEA(BaseModel):
    __tablename__ = "fmea"
    fmea_number: Mapped[str] = mapped_column(String(50), nullable=False)
    process_step: Mapped[str | None] = mapped_column(String(200), nullable=True)
    failure_mode: Mapped[str | None] = mapped_column(String(500), nullable=True)
    rpn: Mapped[int] = mapped_column(Integer, default=0)
    severity_rating: Mapped[int] = mapped_column(Integer, default=1)
    occurrence_rating: Mapped[int] = mapped_column(Integer, default=1)
    detection_rating: Mapped[int] = mapped_column(Integer, default=1)
    control_method: Mapped[str | None] = mapped_column(String(500), nullable=True)
