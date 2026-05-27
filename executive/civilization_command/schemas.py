"""ECC schemas ??Pydantic v2 BaseModel classes for the civilization command domain."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class CivilizationCommandPosture(BaseModel):
    """Overall civilization command posture snapshot."""

    posture_id: str = Field(default_factory=lambda: "CCP-0001")
    overall_status: str = "OPERATIONAL"
    civilization_regions: int = 0
    stable_regions: int = 0
    degraded_regions: int = 0
    critical_regions: int = 0
    posture_trend: str = "STABLE"
    last_updated: datetime = Field(default_factory=datetime.utcnow)


class SovereignIntelligenceAtlas(BaseModel):
    """Atlas of sovereign intelligence nodes and unmapped zones."""

    atlas_id: str = Field(default_factory=lambda: "SIA-0001")
    mapped_regions: int = 0
    total_intelligence_nodes: int = 0
    intelligence_density: float = 0.0
    atlas_completeness_pct: float = 0.0
    unmapped_zones: list[str] = Field(default_factory=list)
    generated_at: datetime = Field(default_factory=datetime.utcnow)


class ConstitutionalStabilityMap(BaseModel):
    """Heatmap of constitutional stability across tracked constitutions."""

    map_id: str = Field(default_factory=lambda: "CSM-0001")
    tracked_constitutions: int = 0
    stable_count: int = 0
    drifting_count: int = 0
    unstable_count: int = 0
    stability_heatmap: dict[str, float] = Field(default_factory=dict)
    overall_stability_score: float = 0.0


class EcosystemEntropyHeatmap(BaseModel):
    """Entropy levels across monitored ecosystems."""

    heatmap_id: str = Field(default_factory=lambda: "EEH-0001")
    monitored_ecosystems: int = 0
    entropy_levels: dict[str, float] = Field(default_factory=dict)
    high_entropy_zones: list[str] = Field(default_factory=list)
    entropy_trend: str = "STABLE"
    heatmap_score: float = 0.0


class GovernanceTreatyMatrix(BaseModel):
    """Governance treaty compliance and violation matrix."""

    matrix_id: str = Field(default_factory=lambda: "GTM-0001")
    total_treaties: int = 0
    active_treaties: int = 0
    treaty_violations: int = 0
    treaty_compliance_pct: float = 0.0
    pending_ratifications: int = 0


class ExistentialRiskDashboard(BaseModel):
    """Dashboard detailing existential risk categories and severity."""

    dashboard_id: str = Field(default_factory=lambda: "ERD-0001")
    risk_categories: list[str] = Field(default_factory=list)
    severity_distribution: dict[str, int] = Field(default_factory=dict)
    mitigated_risks: int = 0
    unmitigated_risks: int = 0
    dashboard_score: float = 0.0


class CivilizationResiliencePosture(BaseModel):
    """Multi-factor resilience posture for the civilization system."""

    posture_id: str = Field(default_factory=lambda: "CRP-0001")
    resilience_score: float = 0.0
    recovery_capability_pct: float = 0.0
    adaptation_capacity: float = 0.0
    shock_absorption: float = 0.0
    resilience_trajectory: str = "STABLE"


class AutonomousEvolutionReadiness(BaseModel):
    """Readiness assessment for autonomous evolution capacity."""

    readiness_id: str = Field(default_factory=lambda: "AER-0001")
    current_autonomy_level: float = 0.0
    projected_autonomy_30d: float = 0.0
    projected_autonomy_90d: float = 0.0
    evolution_gates: list[str] = Field(default_factory=list)
    readiness_score: float = 0.0


class CivilizationCommandReport(BaseModel):
    """Top-level civilization command assessment report aggregating all sub-analyses."""

    report_id: str = Field(default_factory=lambda: "ECC-00010101-000000-00000000")
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    command_posture: CivilizationCommandPosture = Field(
        default_factory=CivilizationCommandPosture
    )
    intelligence_atlas: SovereignIntelligenceAtlas = Field(
        default_factory=SovereignIntelligenceAtlas
    )
    stability_map: ConstitutionalStabilityMap = Field(
        default_factory=ConstitutionalStabilityMap
    )
    entropy_heatmap: EcosystemEntropyHeatmap = Field(
        default_factory=EcosystemEntropyHeatmap
    )
    treaty_matrix: GovernanceTreatyMatrix = Field(
        default_factory=GovernanceTreatyMatrix
    )
    existential_dashboard: ExistentialRiskDashboard = Field(
        default_factory=ExistentialRiskDashboard
    )
    resilience_posture: CivilizationResiliencePosture = Field(
        default_factory=CivilizationResiliencePosture
    )
    evolution_readiness: AutonomousEvolutionReadiness = Field(
        default_factory=AutonomousEvolutionReadiness
    )
    overall_civilization_score: float = 0.0
    summary: str = "No assessment performed."
