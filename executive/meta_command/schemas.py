"""EMC schemas — Pydantic v2 BaseModel classes for the meta-command domain."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


def _new_id(suffix: str) -> str:
    return f"EMC-{suffix}-{uuid.uuid4().hex[:8]}"


class MetaCivilizationCommandCenter(BaseModel):
    """Meta-civilization command center status snapshot."""

    __version__: str = "1.0.0"
    command_id: str = Field(default_factory=lambda: _new_id("CMD"))
    active_meta_regions: int = 0
    command_status: str = "STANDBY"
    meta_alert_level: str = "GREEN"
    last_command_update: datetime = Field(default_factory=datetime.utcnow)


class TranscendentGovernanceAtlas(BaseModel):
    """Atlas of transcendent governance structures and transcendence paths."""

    __version__: str = "1.0.0"
    atlas_id: str = Field(default_factory=lambda: _new_id("ATL"))
    mapped_meta_civilizations: int = 0
    transcendence_paths: list[str] = Field(default_factory=list)
    atlas_completeness: float = 0.0
    atlas_coverage_score: float = 0.0


class CivilizationCoherenceHeatmap(BaseModel):
    """Heatmap of civilization coherence zones and fragmentation risks."""

    __version__: str = "1.0.0"
    heatmap_id: str = Field(default_factory=lambda: _new_id("CHM"))
    high_coherence_zones: list[str] = Field(default_factory=list)
    low_coherence_zones: list[str] = Field(default_factory=list)
    critical_fragmentation_zones: list[str] = Field(default_factory=list)
    heatmap_resolution: float = 0.0


class ConstitutionalImmortalityTopology(BaseModel):
    """Topology of constitutional immortality nodes and convergence metrics."""

    __version__: str = "1.0.0"
    topology_id: str = Field(default_factory=lambda: _new_id("TOP"))
    immortality_nodes: list[str] = Field(default_factory=list)
    immortality_branches: int = 0
    topology_health: float = 0.0
    convergence_index: float = 0.0


class EcosystemTranscendenceDashboard(BaseModel):
    """Dashboard for ecosystem transcendence trends and stagnation metrics."""

    __version__: str = "1.0.0"
    dashboard_id: str = Field(default_factory=lambda: _new_id("DSH"))
    transcending_ecosystems: int = 0
    stagnant_ecosystems: int = 0
    transcendence_trend: str = "STABLE"
    dashboard_completeness: float = 0.0


class ExistentialSurvivabilityMatrix(BaseModel):
    """Multi-dimensional existential survivability assessment matrix."""

    __version__: str = "1.0.0"
    matrix_id: str = Field(default_factory=lambda: _new_id("MTX"))
    survivability_dimensions: list[str] = Field(default_factory=list)
    dimensional_scores: list[str] = Field(default_factory=list)
    matrix_density: float = 0.0
    overall_survivability: float = 0.0


class AutonomousTranscendenceReadiness(BaseModel):
    """Readiness assessment for autonomous transcendence capabilities."""

    __version__: str = "1.0.0"
    readiness_id: str = Field(default_factory=lambda: _new_id("RDY"))
    readiness_capabilities: list[str] = Field(default_factory=list)
    readiness_percentage: float = 0.0
    critical_readiness_gaps: list[str] = Field(default_factory=list)
    readiness_trajectory: str = "STABLE"


class LongHorizonCivilizationPosture(BaseModel):
    """Long-horizon civilization posture across multiple dimensions."""

    __version__: str = "1.0.0"
    posture_id: str = Field(default_factory=lambda: _new_id("POS"))
    posture_dimensions: list[str] = Field(default_factory=list)
    long_term_stability: float = 0.0
    posture_trend: str = "STABLE"
    posture_assessed_at: datetime = Field(default_factory=datetime.utcnow)


class MetaCommandReport(BaseModel):
    """Top-level meta-command assessment report aggregating all 8 sub-analyses."""

    __version__: str = "1.0.0"

    report_id: str = Field(
        default_factory=lambda: f"EMC-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    command_center: MetaCivilizationCommandCenter | None = None
    governance_atlas: TranscendentGovernanceAtlas | None = None
    coherence_heatmap: CivilizationCoherenceHeatmap | None = None
    immortality_topology: ConstitutionalImmortalityTopology | None = None
    transcendence_dashboard: EcosystemTranscendenceDashboard | None = None
    survivability_matrix: ExistentialSurvivabilityMatrix | None = None
    transcendence_readiness: AutonomousTranscendenceReadiness | None = None
    civilization_posture: LongHorizonCivilizationPosture | None = None

    overall_meta_command_score: float = 0.0
    summary: str = "No assessment performed."
