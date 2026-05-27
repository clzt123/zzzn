from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

PREFIX: str = "PKC"


def _make_id(short: str) -> str:
    return f"{PREFIX}-{short}-{uuid.uuid4().hex[:8]}"


class GlobalKnowledgeContinuumSegment(BaseModel):
    __version__: str = "1.0.0"

    segment_id: str = Field(default_factory=lambda: _make_id("KS"))
    knowledge_domain: str = Field(default="")
    time_period_start: str = Field(default="")
    time_period_end: str = Field(default="")
    key_insights: list[str] = Field(default_factory=list)
    contributing_regions: list[str] = Field(default_factory=list)
    segment_coverage: float = Field(default=0.0)
    predecessor_segment_id: str = Field(default="")
    successor_segment_id: str = Field(default="")
    segment_hash: str = Field(default="")


class FederatedSemanticEvolution(BaseModel):
    __version__: str = "1.0.0"

    evolution_id: str = Field(default_factory=lambda: _make_id("FS"))
    semantic_domain: str = Field(default="")
    evolution_round: int = Field(default=0)
    participating_federations: list[str] = Field(default_factory=list)
    semantic_drift_detected: bool = Field(default=False)
    drift_magnitude: float = Field(default=0.0)
    convergence_score: float = Field(default=0.0)
    merged_ontology_version: str = Field(default="")
    evolution_hash: str = Field(default="")


class MultilingualIndustrialKnowledgeFusion(BaseModel):
    __version__: str = "1.0.0"

    fusion_id: str = Field(default_factory=lambda: _make_id("MF"))
    source_languages: list[str] = Field(default_factory=list)
    target_language: str = Field(default="")
    knowledge_domains: list[str] = Field(default_factory=list)
    translation_accuracy: float = Field(default=0.0)
    semantic_preservation_score: float = Field(default=0.0)
    cross_lingual_entity_resolution: float = Field(default=0.0)
    fused_knowledge_artifacts: list[str] = Field(default_factory=list)
    fusion_hash: str = Field(default="")


class LongHorizonKnowledgeFidelity(BaseModel):
    __version__: str = "1.0.0"

    fidelity_id: str = Field(default_factory=lambda: _make_id("KF"))
    knowledge_origin_date: str = Field(default="")
    fidelity_score: float = Field(default=0.0)
    information_loss_rate: float = Field(default=0.0)
    preservation_method: str = Field(default="")
    verification_sources: list[str] = Field(default_factory=list)
    transmission_generations: int = Field(default=0)
    corruption_detected: bool = Field(default=False)
    fidelity_hash: str = Field(default="")


class GlobalCausalGraph(BaseModel):
    __version__: str = "1.0.0"

    graph_id: str = Field(default_factory=lambda: _make_id("GC"))
    root_cause_nodes: list[str] = Field(default_factory=list)
    effect_nodes: list[str] = Field(default_factory=list)
    causal_edges_count: int = Field(default=0)
    causal_strength_mean: float = Field(default=0.0)
    confounding_factors: list[str] = Field(default_factory=list)
    graph_completeness: float = Field(default=0.0)
    verified_edges_pct: float = Field(default=0.0)
    graph_hash: str = Field(default="")


class CrossCulturalKnowledgeBridge(BaseModel):
    __version__: str = "1.0.0"

    bridge_id: str = Field(default_factory=lambda: _make_id("CB"))
    culture_a: str = Field(default="")
    culture_b: str = Field(default="")
    shared_concepts: list[str] = Field(default_factory=list)
    translation_equivalence_score: float = Field(default=0.0)
    cultural_context_preservation: float = Field(default=0.0)
    bridging_artifacts_count: int = Field(default=0)
    knowledge_transfer_success_rate: float = Field(default=0.0)
    bridge_hash: str = Field(default="")


class KnowledgeDecayProjection(BaseModel):
    __version__: str = "1.0.0"

    projection_id: str = Field(default_factory=lambda: _make_id("KD"))
    knowledge_asset: str = Field(default="")
    current_retention_rate: float = Field(default=0.0)
    projected_half_life_years: int = Field(default=0)
    decay_factors: list[str] = Field(default_factory=list)
    refresh_mechanisms: list[str] = Field(default_factory=list)
    criticality_score: float = Field(default=0.0)
    preservation_urgency: float = Field(default=0.0)
    projection_hash: str = Field(default="")


class PlanetaryKnowledgeReport(BaseModel):
    __version__: str = "1.0.0"

    report_id: str = Field(default="")
    continuum_segment: GlobalKnowledgeContinuumSegment | None = Field(default=None)
    semantic_evolution: FederatedSemanticEvolution | None = Field(default=None)
    multilingual_fusion: MultilingualIndustrialKnowledgeFusion | None = Field(default=None)
    knowledge_fidelity: LongHorizonKnowledgeFidelity | None = Field(default=None)
    global_causal: GlobalCausalGraph | None = Field(default=None)
    cross_cultural: CrossCulturalKnowledgeBridge | None = Field(default=None)
    knowledge_decay: KnowledgeDecayProjection | None = Field(default=None)
    overall_planetary_knowledge_score: float = Field(default=0.0)
    summary: str = Field(default="")
    generated_at: datetime = Field(default_factory=datetime.utcnow)
