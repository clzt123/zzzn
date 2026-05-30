"""domain/trace/entities.py — 追溯性领域实体。

本模块定义了批次追溯和影响分析相关的领域实体，
支持质量问题追溯和影响范围评估。
"""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class BatchTraceResult:
    """批次追溯结果实体。

    Attributes:
        batch_number: 追溯的批次编号。
        impacted_work_orders: 受影响的工单列表。
        impacted_products: 受影响的产品列表。
        impacted_customers: 受影响的客户列表。
        shipped_quantity: 已发货数量。
        traversal_depth: 追溯遍历深度。
    """

    batch_number: str
    impacted_work_orders: list[str] = field(default_factory=list)
    impacted_products: list[str] = field(default_factory=list)
    impacted_customers: list[str] = field(default_factory=list)
    shipped_quantity: int = 0
    traversal_depth: int = 0


@dataclass
class ImpactAnalysis:
    """影响分析实体，表示对特定问题的影响范围评估。

    Attributes:
        source_id: 影响源标识。
        source_type: 影响源类型（如 defect, batch, equipment）。
        impacted_items: 受影响的项目列表，每项为包含详情信息的字典。
        risk_level: 风险等级评估。
        traced_at: 追溯执行时间。
    """

    source_id: str
    source_type: str
    impacted_items: list[dict] = field(default_factory=list)
    risk_level: str = "low"
    traced_at: datetime | None = None
