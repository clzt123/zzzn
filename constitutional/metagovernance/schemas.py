from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class SelfEvolvingMetaConstitution(BaseModel):
    __version__: str = "1.0.0"
    meta_id: str = Field(
        default_factory=lambda: f"CMG-SEMC-{uuid.uuid4().hex[:8]}"
    )
    evolution_generations: int = Field(default=0, ge=0)
    self_modification_count: int = Field(default=0, ge=0)
    evolution_stability: float = Field(default=0.0, ge=0.0, le=1.0)
    meta_adaptation_score: float = Field(default=0.0, ge=0.0, le=1.0)


class ConstitutionalTranscendence(BaseModel):
    __version__: str = "1.0.0"
    transcendence_id: str = Field(
        default_factory=lambda: f"CMG-CTRC-{uuid.uuid4().hex[:8]}"
    )
    transcendence_stages: list[str] = Field(default_factory=list)
    current_stage: int = Field(default=0, ge=0)
    transcendence_progress: float = Field(default=0.0, ge=0.0, le=1.0)
    transcendence_integrity: float = Field(default=0.0, ge=0.0, le=1.0)


class RecursiveGovernanceInheritance(BaseModel):
    __version__: str = "1.0.0"
    inheritance_id: str = Field(
        default_factory=lambda: f"CMG-RGIH-{uuid.uuid4().hex[:8]}"
    )
    ancestor_constitutions: list[str] = Field(default_factory=list)
    recursion_depth: int = Field(default=0, ge=0)
    inheritance_fidelity: float = Field(default=0.0, ge=0.0, le=1.0)
    recursive_stability: float = Field(default=0.0, ge=0.0, le=1.0)


class ConstitutionalImmortalityReplay(BaseModel):
    __version__: str = "1.0.0"
    replay_id: str = Field(
        default_factory=lambda: f"CMG-CIRP-{uuid.uuid4().hex[:8]}"
    )
    original_meta_hash: str = Field(default="")
    replay_steps: list[str] = Field(default_factory=list)
    replay_fidelity: float = Field(default=0.0, ge=0.0, le=1.0)
    immortality_verified: bool = Field(default=False)


class AmendmentSurvivabilityModel(BaseModel):
    __version__: str = "1.0.0"
    survivability_id: str = Field(
        default_factory=lambda: f"CMG-ASVM-{uuid.uuid4().hex[:8]}"
    )
    amendment_scenarios: list[str] = Field(default_factory=list)
    survival_probability: float = Field(default=0.0, ge=0.0, le=1.0)
    extinction_risk: float = Field(default=0.0, ge=0.0, le=1.0)
    robustness_index: float = Field(default=0.0, ge=0.0, le=1.0)


class GovernanceContinuityGraph(BaseModel):
    __version__: str = "1.0.0"
    graph_id: str = Field(
        default_factory=lambda: f"CMG-GVCT-{uuid.uuid4().hex[:8]}"
    )
    continuity_nodes: list[str] = Field(default_factory=list)
    continuity_edges: list[str] = Field(default_factory=list)
    graph_density: float = Field(default=0.0, ge=0.0, le=1.0)
    continuity_path_count: int = Field(default=0, ge=0)


class SovereignConstitutionalLineage(BaseModel):
    __version__: str = "1.0.0"
    lineage_id: str = Field(
        default_factory=lambda: f"CMG-SCLG-{uuid.uuid4().hex[:8]}"
    )
    root_constitution: str = Field(default="")
    lineage_chain: list[str] = Field(default_factory=list)
    lineage_depth: int = Field(default=0, ge=0)
    lineage_integrity: float = Field(default=0.0, ge=0.0, le=1.0)


class MetaGovernanceReport(BaseModel):
    __version__: str = "1.0.0"
    report_id: str = Field(
        default_factory=lambda: (
            f"CMG-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}"
            f"-{uuid.uuid4().hex[:8]}"
        )
    )
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    self_evolving_meta: Optional[SelfEvolvingMetaConstitution] = Field(default=None)
    constitutional_transcendence: Optional[ConstitutionalTranscendence] = Field(
        default=None
    )
    recursive_inheritance: Optional[RecursiveGovernanceInheritance] = Field(
        default=None
    )
    immortality_replay: Optional[ConstitutionalImmortalityReplay] = Field(default=None)
    amendment_survivability: Optional[AmendmentSurvivabilityModel] = Field(default=None)
    governance_continuity: Optional[GovernanceContinuityGraph] = Field(default=None)
    constitutional_lineage: Optional[SovereignConstitutionalLineage] = Field(
        default=None
    )
    overall_metagovernance_score: float = Field(default=0.0, ge=0.0, le=1.0)
    summary: str = Field(default="")
