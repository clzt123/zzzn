"""models/product.py — 产品 ORM 模型。

定义产品主数据的数据表模型，记录产品编码、名称和BOM版本。
"""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from models.base import BaseModel


class Product(BaseModel):
    """产品 ORM 模型，映射到 products 表。

    Attributes:
        product_code: 产品编码（非空，带索引）。
        product_name: 产品名称（可选）。
        bom_version: BOM（物料清单）版本号（可选）。
    """

    __tablename__ = "products"
    product_code: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    product_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    bom_version: Mapped[str | None] = mapped_column(String(20), nullable=True)
