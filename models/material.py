"""models/material.py"""
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from models.base import BaseModel


class Material(BaseModel):
    __tablename__ = "materials"
    material_code: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    material_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    supplier: Mapped[str | None] = mapped_column(String(200), nullable=True)
    batch: Mapped[str | None] = mapped_column(String(100), nullable=True)
