"""models/defect.py — 缺陷 ORM 模型。

定义生产缺陷的数据表模型，记录缺陷编码、类型、严重程度、位置等核心信息。
"""

from datetime import datetime
from sqlalchemy import String, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from models.base import BaseModel


class Defect(BaseModel):
    """缺陷 ORM 模型，映射到 defects 表。

    Attributes:
        defect_code: 缺陷编码（如 D-001），带索引。
        defect_type: 缺陷类型（如 bridging, open_circuit）。
        severity: 严重程度（如 critical, major, minor）。
        station: 发现工位。
        production_line: 生产线。
        material_batch: 关联的物料批次。
        equipment_id: 关联的设备标识。
        work_order_id: 关联的工单标识。
        symptom: 缺陷症状描述。
        status: 缺陷状态（如 open, closed）。
        detected_at: 检测发现时间。
        resolved_at: 解决关闭时间。
        image_url: 缺陷图片URL。
        rca_result: 根因分析结果（JSON 文本）。
    """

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
