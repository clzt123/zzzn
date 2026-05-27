"""executive/command_center/schemas — typed schemas for command center"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class LivePlatformPosture(BaseModel):
    """Current platform posture snapshot."""

    posture_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    overall_status: Literal["healthy", "degraded", "critical", "unknown"] = "unknown"
    active_incidents: int = 0
    services_healthy: int = 0
    services_degraded: int = 0
    services_down: int = 0


class ActiveIncident(BaseModel):
    """Currently active incident summary."""

    incident_id: str
    __version__: str = "1.0.0"

    title: str = ""
    severity: str = "sev3"
    state: str = "detected"
    started_at: datetime = Field(default_factory=datetime.utcnow)
    affected_tenants: list[str] = Field(default_factory=list)


class ReliabilityHeatmap(BaseModel):
    """Reliability heatmap data point."""

    heatmap_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    services: dict[str, float] = Field(default_factory=dict)
    zones: list[str] = Field(default_factory=list)
    scores: list[float] = Field(default_factory=list)


class FactoryOperationalRanking(BaseModel):
    """Per-factory operational ranking."""

    ranking_id: str
    __version__: str = "1.0.0"

    factory_id: str
    rank: int = 0
    score: float = Field(default=0.0, ge=0.0, le=100.0)
    trend: Literal["up", "down", "flat"] = "flat"
    status: Literal["excellent", "good", "fair", "poor"] = "fair"


class AIGovernanceHealth(BaseModel):
    """AI governance health summary."""

    health_id: str
    __version__: str = "1.0.0"

    schema_compliance_pct: float = Field(default=100.0, ge=0.0, le=100.0)
    cross_layer_violations: int = 0
    observability_gaps: int = 0
    untyped_payloads: int = 0
    overall_grade: Literal["A", "B", "C", "D", "F"] = "A"


class ScalingPressure(BaseModel):
    """Projected scaling pressure indicator."""

    pressure_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    service: str
    current_pressure: float = Field(default=0.0, ge=0.0, le=100.0)
    projected_pressure_24h: float = Field(default=0.0, ge=0.0, le=100.0)
    recommendation: str = ""


class CostEfficiencyTrend(BaseModel):
    """Cost efficiency trend over time."""

    trend_id: str
    __version__: str = "1.0.0"

    current_monthly_cost: float = 0.0
    previous_monthly_cost: float = 0.0
    trend_pct: float = 0.0
    direction: Literal["up", "down", "flat"] = "flat"


class RecoveryReadinessScore(BaseModel):
    """Composite recovery readiness assessment."""

    readiness_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    overall_score: float = Field(default=0.0, ge=0.0, le=100.0)
    backup_health: float = Field(default=0.0, ge=0.0, le=100.0)
    rollback_readiness: float = Field(default=0.0, ge=0.0, le=100.0)
    failover_tested: bool = False
    grade: Literal["A", "B", "C", "D", "F"] = "C"


class CommandCenterReport(BaseModel):
    """Complete executive command center report."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    posture: LivePlatformPosture | None = None
    active_incidents: list[ActiveIncident] = Field(default_factory=list)
    heatmap: ReliabilityHeatmap | None = None
    factory_rankings: list[FactoryOperationalRanking] = Field(default_factory=list)
    governance_health: AIGovernanceHealth | None = None
    scaling_pressures: list[ScalingPressure] = Field(default_factory=list)
    cost_trend: CostEfficiencyTrend | None = None
    recovery_readiness: RecoveryReadinessScore | None = None
    summary: str = ""
    overall_posture: Literal["healthy", "degraded", "critical", "unknown"] = "unknown"
