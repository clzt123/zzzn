"""executive/schemas — Pydantic v2 schemas for executive reporting"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class WeeklyExecutiveSummary(BaseModel):
    """Weekly summary for executive stakeholders."""

    week_start: str  # YYYY-MM-DD
    week_end: str  # YYYY-MM-DD
    overall_status: Literal["healthy", "warning", "critical"] = "healthy"
    key_highlights: list[str] = Field(default_factory=list)
    key_risks: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)


class PlatformRiskSummary(BaseModel):
    """Platform-level risk assessment."""

    risk_level: Literal["low", "medium", "high", "critical"] = "low"
    trend: Literal["improving", "stable", "degrading"] = "stable"
    top_risks: list[str] = Field(default_factory=list)
    mitigated_risks: list[str] = Field(default_factory=list)
    risk_score: float = Field(default=0.0, ge=0.0, le=100.0)


class ReliabilityTrend(BaseModel):
    """Reliability trend over time."""

    metric_name: str
    values: list[float] = Field(default_factory=list)
    timestamps: list[str] = Field(default_factory=list)
    trend: Literal["improving", "stable", "degrading"] = "stable"
    current_value: float = 0.0
    change_pct: float = 0.0


class CostEfficiencyTrend(BaseModel):
    """Cost efficiency trend analysis."""

    period: str
    total_tokens: int = 0
    total_cost_usd: float = 0.0
    successful_analyses: int = 0
    cost_per_successful_analysis: float = 0.0
    trend: Literal["improving", "stable", "degrading"] = "stable"


class AIGovernancePosture(BaseModel):
    """AI governance posture scoring across 6 categories."""

    schema_compliance: float = Field(default=100.0, ge=0.0, le=100.0)
    cross_layer_isolation: float = Field(default=100.0, ge=0.0, le=100.0)
    observability_coverage: float = Field(default=100.0, ge=0.0, le=100.0)
    rollback_readiness: float = Field(default=100.0, ge=0.0, le=100.0)
    prompt_versioning: float = Field(default=100.0, ge=0.0, le=100.0)
    payload_typing: float = Field(default=100.0, ge=0.0, le=100.0)
    overall_posture: float = Field(default=100.0, ge=0.0, le=100.0)
    posture_level: Literal["excellent", "good", "fair", "poor"] = "excellent"


class FactoryRanking(BaseModel):
    """Per-factory ranking with trend arrows."""

    factory_id: str
    rank: int = 0
    overall_score: float = Field(default=100.0, ge=0.0, le=100.0)
    previous_score: float | None = None
    trend: Literal["up", "down", "flat"] = "flat"
    component_scores: dict[str, float] = Field(default_factory=dict)


class ExecutiveReport(BaseModel):
    """Complete executive intelligence report."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    weekly_summary: WeeklyExecutiveSummary | None = None
    risk_summary: PlatformRiskSummary | None = None
    reliability_trends: list[ReliabilityTrend] = Field(default_factory=list)
    cost_efficiency: CostEfficiencyTrend | None = None
    governance_posture: AIGovernancePosture | None = None
    factory_rankings: list[FactoryRanking] = Field(default_factory=list)
    summary: str = ""
