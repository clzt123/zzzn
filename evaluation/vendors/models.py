"""evaluation/vendors/models.py — typed Pydantic schemas for vendor comparison"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class TokenUsageStats(BaseModel):
    """Token usage for a single LLM call."""
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    cost_usd: float = 0.0


class VendorMetrics(BaseModel):
    """Aggregated metrics for a single vendor across all benchmark cases."""
    model_config = {"protected_namespaces": ()}
    vendor_name: str
    model_name: str
    total_cases: int = 0
    pass_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    hallucination_score: float = Field(default=0.0, ge=0.0, le=1.0)
    citation_score: float = Field(default=0.0, ge=0.0, le=1.0)
    calibration_ece: float = 0.0
    tool_call_correctness: float = Field(default=0.0, ge=0.0, le=1.0)
    deterministic_replay_score: float = Field(default=0.0, ge=0.0, le=1.0)
    composite_score: float = Field(default=0.0, ge=0.0, le=1.0)
    latency_avg_ms: float = 0.0
    latency_p95_ms: float = 0.0
    latency_p99_ms: float = 0.0
    total_cost_usd: float = 0.0
    total_tokens: int = 0
    token_usage: TokenUsageStats = Field(default_factory=TokenUsageStats)


class VendorPricing(BaseModel):
    """Pricing information for a vendor/model combination."""
    model_config = {"protected_namespaces": ()}
    vendor_name: str
    model_name: str
    input_cost_per_1m_tokens: float
    output_cost_per_1m_tokens: float
    currency: str = "USD"


class VendorComparisonReport(BaseModel):
    """Aggregate report comparing multiple LLM vendors."""
    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    benchmark_report_id: str | None = None
    vendors_compared: list[str] = Field(default_factory=list)
    metrics: dict[str, VendorMetrics] = Field(default_factory=dict)
    ranking: list[str] = Field(default_factory=list, description="Vendor names ordered by composite_score desc")
    pricing: dict[str, VendorPricing] = Field(default_factory=dict)
    summary: str = ""
    mode: str = Field(default="offline", description="offline | online")
