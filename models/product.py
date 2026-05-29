"""models/product.py"""
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from models.base import BaseModel


class Product(BaseModel):
    __tablename__ = "products"
    product_code: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    product_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    bom_version: Mapped[str | None] = mapped_column(String(20), nullable=True)
