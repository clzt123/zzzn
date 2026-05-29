"""domain/trace/entities.py"""
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class BatchTraceResult:
    batch_number: str
    impacted_work_orders: list[str] = field(default_factory=list)
    impacted_products: list[str] = field(default_factory=list)
    impacted_customers: list[str] = field(default_factory=list)
    shipped_quantity: int = 0
    traversal_depth: int = 0


@dataclass
class ImpactAnalysis:
    source_id: str
    source_type: str
    impacted_items: list[dict] = field(default_factory=list)
    risk_level: str = "low"
    traced_at: datetime | None = None
