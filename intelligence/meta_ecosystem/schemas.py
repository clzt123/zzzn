"""Pydantic v2 schemas for the Meta Ecosystem."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class MetaIntelligenceEcosystem(BaseModel):
    """Represents a meta intelligence ecosystem with diversity, complexity, and health metrics."""

    __version__: str = "1.0.0"

    ecosystem_id: str = Field(default_factory=lambda: f"IME-ECO-{uuid.uuid4().hex[:8]}")
    connected_meta_intelligences: int = Field(default=0)
    intelligence_diversity_index: float = Field(default=0.0)
    ecosystem_complexity: float = Field(default=0.0)
    meta_ecosystem_health: float = Field(default=0.0)


class SupraCivilizationCognitionExchange(BaseModel):
    """Represents a supra-civilization cognition exchange with coherence tracking."""

    __version__: str = "1.0.0"

    exchange_id: str = Field(default_factory=lambda: f"IME-EXC-{uuid.uuid4().hex[:8]}")
    participating_civilizations: list[str] = Field(default_factory=list)
    cognitive_exchange_volume: int = Field(default=0)
    exchange_coherence: float = Field(default=0.0)
    cross_civilization_insights: int = Field(default=0)


class AdaptiveEcosystemTranscendence(BaseModel):
    """Represents adaptive transcendence cycles within the ecosystem."""

    __version__: str = "1.0.0"

    transcendence_id: str = Field(default_factory=lambda: f"IME-TRN-{uuid.uuid4().hex[:8]}")
    adaptation_cycles: int = Field(default=0)
    transcendence_threshold: float = Field(default=0.0)
    adaptation_success_rate: float = Field(default=0.0)
    transcendence_readiness: float = Field(default=0.0)


class EntropyResistantCoordination(BaseModel):
    """Represents entropy-resistant coordination with robustness measurement."""

    __version__: str = "1.0.0"

    coordination_id: str = Field(default_factory=lambda: f"IME-CRD-{uuid.uuid4().hex[:8]}")
    entropy_sources: list[str] = Field(default_factory=list)
    resistance_strategies: list[str] = Field(default_factory=list)
    current_entropy_level: float = Field(default=0.0)
    coordination_robustness: float = Field(default=0.0)


class IntelligenceBiodiversityPreservation(BaseModel):
    """Represents intelligence biodiversity preservation with endangered type tracking."""

    __version__: str = "1.0.0"

    preservation_id: str = Field(default_factory=lambda: f"IME-PRS-{uuid.uuid4().hex[:8]}")
    intelligence_types: list[str] = Field(default_factory=list)
    biodiversity_index: float = Field(default=0.0)
    endangered_types: list[str] = Field(default_factory=list)
    preservation_effectiveness: float = Field(default=0.0)


class MultiContinuumCognitionBalancing(BaseModel):
    """Represents multi-continuum cognition balancing and cross-continuum harmony."""

    __version__: str = "1.0.0"

    balancing_id: str = Field(default_factory=lambda: f"IME-BAL-{uuid.uuid4().hex[:8]}")
    continuum_domains: list[str] = Field(default_factory=list)
    cognition_load_distribution: float = Field(default=0.0)
    balancing_stability: float = Field(default=0.0)
    cross_continuum_harmony: float = Field(default=0.0)


class ResilientEcosystemPropagation(BaseModel):
    """Represents resilient propagation of ecosystem capabilities across targets."""

    __version__: str = "1.0.0"

    propagation_id: str = Field(default_factory=lambda: f"IME-PRP-{uuid.uuid4().hex[:8]}")
    source_ecosystem: str = Field(default="")
    propagation_targets: list[str] = Field(default_factory=list)
    resilience_transfer_rate: float = Field(default=0.0)
    propagation_signature: str = Field(default="")


class MetaEcosystemReport(BaseModel):
    """Aggregate report of the entire meta ecosystem state across all seven dimensions."""

    __version__: str = "1.0.0"

    report_id: str = Field(default_factory=lambda: f"IME-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}")
    generated_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    meta_intelligence: MetaIntelligenceEcosystem | None = Field(default=None)
    supra_cognition: SupraCivilizationCognitionExchange | None = Field(default=None)
    adaptive_transcendence: AdaptiveEcosystemTranscendence | None = Field(default=None)
    entropy_resistance: EntropyResistantCoordination | None = Field(default=None)
    biodiversity_preservation: IntelligenceBiodiversityPreservation | None = Field(default=None)
    continuum_balancing: MultiContinuumCognitionBalancing | None = Field(default=None)
    resilience_propagation: ResilientEcosystemPropagation | None = Field(default=None)
    overall_meta_ecosystem_score: float = Field(default=0.0)
    summary: str = Field(default="")
