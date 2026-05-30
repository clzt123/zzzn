"""models/fmea.py — FMEA（失效模式与影响分析）ORM 模型。

定义 FMEA 分析记录的数据表模型，记录失效模式、风险优先级数(RPN)和评分。
"""

from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column
from models.base import BaseModel


class FMEA(BaseModel):
    """FMEA ORM 模型，映射到 fmea 表。

    用于记录失效模式与影响分析，RPN = Severity x Occurrence x Detection。

    Attributes:
        fmea_number: FMEA 编号（非空）。
        process_step: 工艺步骤描述（可选）。
        failure_mode: 失效模式描述（可选）。
        rpn: 风险优先级数（Risk Priority Number）。
        severity_rating: 严重度评分（1-10）。
        occurrence_rating: 发生频度评分（1-10）。
        detection_rating: 检测难度评分（1-10）。
        control_method: 控制方法描述（可选）。
    """

    __tablename__ = "fmea"
    fmea_number: Mapped[str] = mapped_column(String(50), nullable=False)
    process_step: Mapped[str | None] = mapped_column(String(200), nullable=True)
    failure_mode: Mapped[str | None] = mapped_column(String(500), nullable=True)
    rpn: Mapped[int] = mapped_column(Integer, default=0)
    severity_rating: Mapped[int] = mapped_column(Integer, default=1)
    occurrence_rating: Mapped[int] = mapped_column(Integer, default=1)
    detection_rating: Mapped[int] = mapped_column(Integer, default=1)
    control_method: Mapped[str | None] = mapped_column(String(500), nullable=True)
