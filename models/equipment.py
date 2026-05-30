"""models/equipment.py — 设备 ORM 模型。

定义生产设备的数据表模型，记录设备编码、类型、位置和状态。
"""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from models.base import BaseModel


class Equipment(BaseModel):
    """设备 ORM 模型，映射到 equipment 表。

    Attributes:
        equipment_code: 设备编码（非空，带索引）。
        equipment_type: 设备类型（如 pick_and_place, reflow_oven）。
        station: 所属工位（可选）。
        production_line: 所属生产线（可选）。
        status: 设备状态（如 active, maintenance, decommissioned）。
        last_calibration: 最近一次校准日期（可选）。
    """

    __tablename__ = "equipment"
    equipment_code: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    equipment_type: Mapped[str] = mapped_column(String(50), nullable=False)
    station: Mapped[str | None] = mapped_column(String(100), nullable=True)
    production_line: Mapped[str | None] = mapped_column(String(100), nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="active")
    last_calibration: Mapped[str | None] = mapped_column(String(50), nullable=True)
