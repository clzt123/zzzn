"""operations/cost/schemas — typed schemas for cost intelligence"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Token Cost Forecast
# ---------------------------------------------------------------------------

class TokenCostForecast(BaseModel):
    """Linear regression token cost projection."""

    forecast_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    vendor: str
    current_daily_cost: float = Field(default=0.0, ge=0.0)
    projected_daily_cost_7d: float = Field(default=0.0, ge=0.0)
    projected_monthly_cost: float = Field(default=0.0, ge=0.0)
    trend: Literal["rising", "falling", "stable"] = "stable"
    confidence: float = Field(default=0.8, ge=0.0, le=1.0)


# ---------------------------------------------------------------------------
# Vendor Cost Breakdown
# ---------------------------------------------------------------------------

class VendorCostBreakdown(BaseModel):
    """Cost breakdown per vendor."""

    breakdown_id: str
    __version__: str = "1.0.0"

    vendor: str
    total_cost: float = Field(default=0.0, ge=0.0)
    token_count: int = Field(default=0, ge=0)
    cost_per_1k_tokens: float = Field(default=0.0, ge=0.0)
    percentage_of_total: float = Field(default=0.0, ge=0.0, le=100.0)


# ---------------------------------------------------------------------------
# RCA Cost Analysis
# ---------------------------------------------------------------------------

class RCACostAnalysis(BaseModel):
    """Cost per successful root-cause analysis."""

    analysis_id: str
    __version__: str = "1.0.0"

    total_rca_attempts: int = Field(default=0, ge=0)
    successful_rcas: int = Field(default=0, ge=0)
    total_token_cost: float = Field(default=0.0, ge=0.0)
    cost_per_successful_rca: float = Field(default=0.0, ge=0.0)
    efficiency_ratio: float = Field(default=0.0, ge=0.0, le=1.0)


# ---------------------------------------------------------------------------
# Tenant Cost Attribution
# ---------------------------------------------------------------------------

class TenantCostAttribution(BaseModel):
    """Per-tenant cost breakdown."""

    attribution_id: str
    __version__: str = "1.0.0"

    tenant_id: str
    total_cost: float = Field(default=0.0, ge=0.0)
    token_usage: int = Field(default=0, ge=0)
    rca_count: int = Field(default=0, ge=0)
    percentage_of_platform_total: float = Field(default=0.0, ge=0.0, le=100.0)


# ---------------------------------------------------------------------------
# Anomaly Cost Detection
# ---------------------------------------------------------------------------

class AnomalyCostDetection(BaseModel):
    """Z-score based cost anomaly detection result."""

    detection_id: str
    __version__: str = "1.0.0"
    detected_at: datetime = Field(default_factory=datetime.utcnow)

    vendor: str
    current_cost: float = Field(default=0.0, ge=0.0)
    mean_cost: float = Field(default=0.0, ge=0.0)
    z_score: float = Field(default=0.0)
    is_anomaly: bool = Field(default=False)
    severity: Literal["none", "low", "medium", "high", "critical"] = "none"


# ---------------------------------------------------------------------------
# Idle Resource Detection
# ---------------------------------------------------------------------------

class IdleResourceDetection(BaseModel):
    """Detection of idle GPU/CPU resources."""

    detection_id: str
    __version__: str = "1.0.0"
    detected_at: datetime = Field(default_factory=datetime.utcnow)

    resource_type: Literal["gpu", "cpu", "memory", "disk"]
    resource_id: str
    utilization_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    idle_threshold_pct: float = Field(default=10.0, ge=0.0, le=100.0)
    is_idle: bool = Field(default=False)
    estimated_monthly_waste: float = Field(default=0.0, ge=0.0)


# ---------------------------------------------------------------------------
# Efficiency Score
# ---------------------------------------------------------------------------

class EfficiencyScore(BaseModel):
    """GPU/CPU utilization efficiency scoring."""

    score_id: str
    __version__: str = "1.0.0"
    scored_at: datetime = Field(default_factory=datetime.utcnow)

    resource_type: str
    avg_utilization_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    peak_utilization_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    efficiency_score: float = Field(default=0.0, ge=0.0, le=100.0)
    grade: Literal["A", "B", "C", "D", "F"] = "C"


# ---------------------------------------------------------------------------
# Cost Hotspot
# ---------------------------------------------------------------------------

class CostHotspot(BaseModel):
    """Identified cost hotspot for optimization."""

    hotspot_id: str
    __version__: str = "1.0.0"

    area: str
    current_monthly_cost: float = Field(default=0.0, ge=0.0)
    potential_savings: float = Field(default=0.0, ge=0.0)
    recommendation: str = ""


# ---------------------------------------------------------------------------
# Monthly Projection
# ---------------------------------------------------------------------------

class MonthlyProjection(BaseModel):
    """Monthly cost projection with confidence interval."""

    projection_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    month: str
    projected_total_cost: float = Field(default=0.0, ge=0.0)
    lower_bound: float = Field(default=0.0, ge=0.0)
    upper_bound: float = Field(default=0.0, ge=0.0)
    confidence_interval_95: tuple[float, float] | None = Field(default=None)


# ---------------------------------------------------------------------------
# Cost Intelligence Report
# ---------------------------------------------------------------------------

class CostIntelligenceReport(BaseModel):
    """Complete cost intelligence analysis report."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    forecasts: list[TokenCostForecast] = Field(default_factory=list)
    vendor_breakdowns: list[VendorCostBreakdown] = Field(default_factory=list)
    rca_analyses: list[RCACostAnalysis] = Field(default_factory=list)
    tenant_attributions: list[TenantCostAttribution] = Field(default_factory=list)
    anomalies: list[AnomalyCostDetection] = Field(default_factory=list)
    idle_resources: list[IdleResourceDetection] = Field(default_factory=list)
    efficiency_scores: list[EfficiencyScore] = Field(default_factory=list)
    hotspots: list[CostHotspot] = Field(default_factory=list)
    monthly_projection: MonthlyProjection | None = None
    total_monthly_cost: float = Field(default=0.0, ge=0.0)
    potential_monthly_savings: float = Field(default=0.0, ge=0.0)
    summary: str = ""
    overall_result: Literal["pending", "healthy", "warning", "critical"] = "pending"
