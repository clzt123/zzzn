"""executive/intelligence_mesh/schemas — typed schemas for executive intelligence mesh"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class EnterprisePostureMap(BaseModel):
    """Enterprise-wide posture intelligence map."""

    map_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    total_regions: int = 0
    regions_by_status: dict[str, int] = Field(default_factory=dict)
    global_status: Literal["healthy", "degraded", "critical", "unknown"] = "unknown"
    posture_trend: Literal["improving", "stable", "deteriorating"] = "stable"


class WorldwideOperationalIntelligence(BaseModel):
    """Worldwide operational intelligence aggregation."""

    intelligence_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    total_active_services: int = 0
    global_incident_rate: float = 0.0
    cross_region_latency_ms: float = 0.0
    failover_readiness_pct: float = Field(default=100.0, ge=0.0, le=100.0)


class CognitiveGovernancePosture(BaseModel):
    """Cognitive governance posture intelligence."""

    posture_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    total_policies: int = 0
    automated_enforcement_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    policy_conflicts_active: int = 0
    audit_readiness_pct: float = Field(default=100.0, ge=0.0, le=100.0)


class PredictiveEnterpriseRisk(BaseModel):
    """Predictive enterprise risk intelligence."""

    risk_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    enterprise_risk_score: float = Field(default=0.0, ge=0.0, le=100.0)
    top_risk_category: str = ""
    risk_momentum: Literal["accelerating", "steady", "decelerating"] = "steady"
    mitigation_readiness_pct: float = Field(default=0.0, ge=0.0, le=100.0)


class StrategicOptimizationOpportunity(BaseModel):
    """Strategic optimization opportunity intelligence."""

    opportunity_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    opportunity_area: str = ""
    estimated_savings: float = 0.0
    implementation_complexity: Literal["low", "medium", "high"] = "medium"
    expected_roi_pct: float = Field(default=0.0, ge=0.0, le=100.0)


class AutonomousReadinessIndex(BaseModel):
    """Autonomous readiness index intelligence."""

    index_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    overall_readiness_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    automation_coverage_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    human_in_the_loop_gates: int = 0
    self_healing_coverage_pct: float = Field(default=0.0, ge=0.0, le=100.0)


class FederationIntelligenceMap(BaseModel):
    """Federation intelligence map across all member regions."""

    map_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    federated_regions: int = 0
    cross_federation_latency_ms: float = 0.0
    data_sovereignty_compliance_pct: float = Field(default=100.0, ge=0.0, le=100.0)
    federation_health_score: float = Field(default=100.0, ge=0.0, le=100.0)


class ExecutiveIntelligenceReport(BaseModel):
    """Complete executive intelligence mesh report."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    posture_map: EnterprisePostureMap | None = None
    operational_intelligence: WorldwideOperationalIntelligence | None = None
    governance_posture: CognitiveGovernancePosture | None = None
    predictive_risk: PredictiveEnterpriseRisk | None = None
    optimization_opportunities: list[StrategicOptimizationOpportunity] = Field(default_factory=list)
    autonomous_readiness: AutonomousReadinessIndex | None = None
    federation_map: FederationIntelligenceMap | None = None
    summary: str = ""
    overall_intelligence_score: float = Field(default=50.0, ge=0.0, le=100.0)
