"""ECCX schemas -- Pydantic v2 BaseModel classes for the continuum command domain."""

from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import uuid4

from pydantic import BaseModel, Field


class ContinuumCommandCenter(BaseModel):
    """Central command center for autonomous interstellar continuum operations."""

    __version__: str = "1.0.0"

    command_id: str = Field(
        default_factory=lambda: f"ECCX-CCC-{uuid4().hex[:8]}"
    )
    active_continuum_regions: int = 0
    command_status: str = "STANDBY"
    continuum_alert_level: str = "NORMAL"
    last_command_update: datetime = Field(default_factory=datetime.utcnow)


class CivilizationContinuityAtlas(BaseModel):
    """Atlas mapping civilization continuity paths and health."""

    __version__: str = "1.0.0"

    atlas_id: str = Field(
        default_factory=lambda: f"ECCX-CCA-{uuid4().hex[:8]}"
    )
    mapped_civilizations: int = 0
    continuity_paths: list[str] = Field(default_factory=list)
    atlas_completeness: float = 0.0
    atlas_health: float = 0.0


class ExistentialGovernanceHeatmap(BaseModel):
    """Heatmap of existential governance risk zones across the continuum."""

    __version__: str = "1.0.0"

    heatmap_id: str = Field(
        default_factory=lambda: f"ECCX-EGH-{uuid4().hex[:8]}"
    )
    high_risk_zones: list[str] = Field(default_factory=list)
    medium_risk_zones: list[str] = Field(default_factory=list)
    low_risk_zones: list[str] = Field(default_factory=list)
    heatmap_coverage: float = 0.0


class EcosystemSurvivabilityDashboard(BaseModel):
    """Dashboard tracking ecosystem survivability across interstellar domains."""

    __version__: str = "1.0.0"

    dashboard_id: str = Field(
        default_factory=lambda: f"ECCX-ESD-{uuid4().hex[:8]}"
    )
    tracked_ecosystems: int = 0
    critical_ecosystems: int = 0
    survivability_trend: str = "STABLE"
    dashboard_score: float = 0.0


class ConstitutionalEvolutionTopology(BaseModel):
    """Topology of constitutional evolution paths and convergence patterns."""

    __version__: str = "1.0.0"

    topology_id: str = Field(
        default_factory=lambda: f"ECCX-CET-{uuid4().hex[:8]}"
    )
    evolution_nodes: list[str] = Field(default_factory=list)
    evolution_branches: int = 0
    topology_coherence: float = 0.0
    convergence_patterns: list[str] = Field(default_factory=list)


class SupraIntelligenceCoordinationMap(BaseModel):
    """Coordination map for supra-intelligence entities across the continuum."""

    __version__: str = "1.0.0"

    map_id: str = Field(
        default_factory=lambda: f"ECCX-SIC-{uuid4().hex[:8]}"
    )
    coordinated_intelligences: int = 0
    coordination_channels: int = 0
    sync_health: float = 0.0
    map_resolution: float = 0.0


class LongHorizonResiliencePosture(BaseModel):
    """Resilience posture assessed over long-horizon interstellar timescales."""

    __version__: str = "1.0.0"

    posture_id: str = Field(
        default_factory=lambda: f"ECCX-LHR-{uuid4().hex[:8]}"
    )
    resilience_dimensions: list[str] = Field(default_factory=list)
    long_term_resilience: float = 0.0
    posture_trend: str = "STABLE"
    posture_assessed_at: datetime = Field(default_factory=datetime.utcnow)


class AutonomousContinuityReadiness(BaseModel):
    """Readiness assessment for fully autonomous continuity operations."""

    __version__: str = "1.0.0"

    readiness_id: str = Field(
        default_factory=lambda: f"ECCX-ACR-{uuid4().hex[:8]}"
    )
    autonomous_capabilities: list[str] = Field(default_factory=list)
    readiness_percentage: float = 0.0
    critical_gaps: list[str] = Field(default_factory=list)
    readiness_trajectory: str = "STABLE"


class ContinuumCommandReport(BaseModel):
    """Top-level continuum command assessment report aggregating all sub-analyses."""

    __version__: str = "1.0.0"

    report_id: str = Field(
        default_factory=lambda: f"ECCX-RPT-{uuid4().hex[:8]}"
    )
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    command_center: Optional[ContinuumCommandCenter] = None
    continuity_atlas: Optional[CivilizationContinuityAtlas] = None
    existential_heatmap: Optional[ExistentialGovernanceHeatmap] = None
    survivability_dashboard: Optional[EcosystemSurvivabilityDashboard] = None
    evolution_topology: Optional[ConstitutionalEvolutionTopology] = None
    coordination_map: Optional[SupraIntelligenceCoordinationMap] = None
    resilience_posture: Optional[LongHorizonResiliencePosture] = None
    continuity_readiness: Optional[AutonomousContinuityReadiness] = None
    overall_continuum_command_score: float = 0.0
    summary: str = "No assessment performed."
