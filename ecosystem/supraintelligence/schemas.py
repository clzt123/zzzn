from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

PREFIX: str = "ESI"


class SupraIntelligenceOrchestration(BaseModel):
    __version__: str = "1.0.0"

    orchestration_id: str = Field(
        default_factory=lambda: f"{PREFIX}-ORCH-{uuid.uuid4().hex[:8]}"
    )
    connected_ecosystems: list[str] = Field(default_factory=list)
    orchestration_layers: int = Field(default=1, ge=1)
    intelligence_flow_rate: float = Field(default=0.0, ge=0.0)
    orchestration_health: float = Field(default=100.0, ge=0.0, le=100.0)


class CollectiveCognitionEquilibrium(BaseModel):
    __version__: str = "1.0.0"

    equilibrium_id: str = Field(
        default_factory=lambda: f"{PREFIX}-EQ-{uuid.uuid4().hex[:8]}"
    )
    participating_intelligences: int = Field(default=1, ge=1)
    cognition_load_distribution: float = Field(default=0.0, ge=0.0, le=1.0)
    equilibrium_stability: float = Field(default=100.0, ge=0.0, le=100.0)
    cognitive_conflict_count: int = Field(default=0, ge=0)


class DistributedIntelligenceMetabolism(BaseModel):
    __version__: str = "1.0.0"

    metabolism_id: str = Field(
        default_factory=lambda: f"{PREFIX}-MET-{uuid.uuid4().hex[:8]}"
    )
    intelligence_throughput: float = Field(default=0.0, ge=0.0)
    energy_efficiency: float = Field(default=100.0, ge=0.0, le=100.0)
    waste_heat_ratio: float = Field(default=0.0, ge=0.0, le=1.0)
    metabolic_health: float = Field(default=100.0, ge=0.0, le=100.0)


class EcosystemAdaptiveBalancing(BaseModel):
    __version__: str = "1.0.0"

    balancing_id: str = Field(
        default_factory=lambda: f"{PREFIX}-BAL-{uuid.uuid4().hex[:8]}"
    )
    adaptation_triggers: list[str] = Field(default_factory=list)
    balancing_actions: int = Field(default=0, ge=0)
    adaptation_success_rate: float = Field(default=100.0, ge=0.0, le=100.0)
    homeostasis_index: float = Field(default=100.0, ge=0.0, le=100.0)


class IntelligenceResiliencePropagation(BaseModel):
    __version__: str = "1.0.0"

    resilience_id: str = Field(
        default_factory=lambda: f"{PREFIX}-RES-{uuid.uuid4().hex[:8]}"
    )
    source_ecosystem: str = Field(default="unknown")
    propagation_targets: list[str] = Field(default_factory=list)
    resilience_transfer_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    propagation_success: bool = Field(default=False)


class CivilizationCoordinationStability(BaseModel):
    __version__: str = "1.0.0"

    coordination_id: str = Field(
        default_factory=lambda: f"{PREFIX}-COORD-{uuid.uuid4().hex[:8]}"
    )
    coordinated_civilizations: int = Field(default=1, ge=1)
    sync_accuracy_pct: float = Field(default=100.0, ge=0.0, le=100.0)
    coordination_latency_ms: float = Field(default=0.0, ge=0.0)
    stability_margin: float = Field(default=100.0, ge=0.0, le=100.0)


class EntropyResistantGovernance(BaseModel):
    __version__: str = "1.0.0"

    governance_id: str = Field(
        default_factory=lambda: f"{PREFIX}-GOV-{uuid.uuid4().hex[:8]}"
    )
    entropy_sources: list[str] = Field(default_factory=list)
    resistance_strategies: list[str] = Field(default_factory=list)
    entropy_level: float = Field(default=0.0, ge=0.0, le=1.0)
    governance_robustness: float = Field(default=100.0, ge=0.0, le=100.0)


class SupraIntelligenceEcosystemReport(BaseModel):
    __version__: str = "1.0.0"

    report_id: str = Field(
        default_factory=lambda: (
            f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}"
            f"-{uuid.uuid4().hex[:8]}"
        )
    )
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    orchestration: Optional[SupraIntelligenceOrchestration] = None
    equilibrium: Optional[CollectiveCognitionEquilibrium] = None
    metabolism: Optional[DistributedIntelligenceMetabolism] = None
    balancing: Optional[EcosystemAdaptiveBalancing] = None
    resilience: Optional[IntelligenceResiliencePropagation] = None
    coordination: Optional[CivilizationCoordinationStability] = None
    entropy_governance: Optional[EntropyResistantGovernance] = None
    overall_ecosystem_score: float = Field(default=0.0, ge=0.0, le=100.0)
    summary: str = Field(default="")
