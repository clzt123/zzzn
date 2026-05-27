"""schemas/trace.py — traceability schemas (v1.0.0)"""
__version__ = "1.0.0"

from pydantic import BaseModel, Field


class BatchTraceRequest(BaseModel):
    material_batch: str | None = None
    work_order: str | None = None
    defect_code: str | None = None


class TraceResponse(BaseModel):
    impacted_products: list[str] = Field(default_factory=list)
    impacted_customers: list[str] = Field(default_factory=list)
    impacted_work_orders: list[str] = Field(default_factory=list)
    shipped_quantity: int = 0
    quarantine_recommendation: str = ""
    trace_id: str = ""
