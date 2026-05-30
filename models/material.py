"""models/material.py — 物料 ORM 模型。

定义生产物料的数据表模型，记录物料编码、名称及供应商信息。
"""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from models.base import BaseModel


class Material(BaseModel):
    """物料 ORM 模型，映射到 materials 表。

    Attributes:
        material_code: 物料编码（非空，带索引）。
        material_name: 物料名称（可选）。
        supplier: 供应商（可选）。
        batch: 批次号（可选）。
    """

    __tablename__ = "materials"
    material_code: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    material_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    supplier: Mapped[str | None] = mapped_column(String(200), nullable=True)
    batch: Mapped[str | None] = mapped_column(String(100), nullable=True)
