"""executive/worldwide/schemas — typed schemas for global command layer"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class GlobalOperationsPosture(BaseModel):
    """Global operations posture snapshot aggregating all regions."""

    posture_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    overall_status: Literal["healthy", "degraded", "critical", "unknown"] = "unknown"
    regions_healthy: int = 0
    regions_degraded: int = 0
    regions_critical: int = 0
    total_regions: int = 0
    active_global_incidents: int = 0


class RegionHealthRanking(BaseModel):
    """Per-region health ranking."""

    ranking_id: str
    __version__: str = "1.0.0"

    region_id: str
    rank: int = 0
    health_score: float = Field(default=0.0, ge=0.0, le=100.0)
    uptime_pct: float = Field(default=100.0, ge=0.0, le=100.0)
    incident_count: int = 0
    status: Literal["excellent", "good", "fair", "poor"] = "fair"
    trend: Literal["up", "down", "flat"] = "flat"


class FederationStabilityMap(BaseModel):
    """Federation-wide stability map including cross-region dependencies."""

    map_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    stability_score: float = Field(default=100.0, ge=0.0, le=100.0)
    region_stabilities: dict[str, float] = Field(default_factory=dict)
    unstable_regions: list[str] = Field(default_factory=list)
    cross_region_dependencies: dict[str, list[str]] = Field(default_factory=dict)
    critical_paths: list[list[str]] = Field(default_factory=list)


class GlobalAIGovernancePosture(BaseModel):
    """Global AI governance posture across all regions."""

    posture_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    overall_compliance_pct: float = Field(default=100.0, ge=0.0, le=100.0)
    regions_compliant: int = 0
    regions_non_compliant: int = 0
    critical_violations: int = 0
    policy_drifts_detected: int = 0
    audit_coverage_pct: float = Field(default=100.0, ge=0.0, le=100.0)


class RegionalCostEfficiency(BaseModel):
    """Cost efficiency analysis for a single region."""

    efficiency_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    region_id: str
    monthly_cost: float = 0.0
    cost_per_request: float = 0.0
    efficiency_score: float = Field(default=100.0, ge=0.0, le=100.0)
    waste_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    optimization_recommendations: list[str] = Field(default_factory=list)
    trend: Literal["improving", "stable", "worsening"] = "stable"


class WorldwideIncidentMap(BaseModel):
    """Worldwide incident map showing all active incidents across regions."""

    map_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    total_active_incidents: int = 0
    incidents_by_region: dict[str, int] = Field(default_factory=dict)
    incidents_by_severity: dict[str, int] = Field(default_factory=dict)
    hottest_region: str = ""
    global_severity: Literal["low", "medium", "high", "critical"] = "low"


class CascadingRiskForecast(BaseModel):
    """Forecast for cascading risks and potential global outages."""

    forecast_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    risk_score: float = Field(default=0.0, ge=0.0, le=100.0)
    predicted_cascades: list[dict] = Field(default_factory=list)
    high_risk_regions: list[str] = Field(default_factory=list)
    probability_of_global_outage: float = Field(default=0.0, ge=0.0, le=1.0)
    recommended_preventions: list[str] = Field(default_factory=list)


class GlobalExecutiveReport(BaseModel):
    """Complete global executive report composing all global command panels."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    posture: GlobalOperationsPosture | None = None
    region_rankings: list[RegionHealthRanking] = Field(default_factory=list)
    stability_map: FederationStabilityMap | None = None
    ai_governance: GlobalAIGovernancePosture | None = None
    cost_efficiencies: list[RegionalCostEfficiency] = Field(default_factory=list)
    incident_map: WorldwideIncidentMap | None = None
    risk_forecast: CascadingRiskForecast | None = None
    summary: str = ""
    overall_grade: Literal["A", "B", "C", "D", "F"] = "C"
