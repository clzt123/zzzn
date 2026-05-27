"""CMF schemas ??Pydantic v2 data models for the meta-cognition fabric."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class MetaCognitionGraph(BaseModel):
    """Graph representation of meta-cognitive reasoning structures."""

    graph_id: str
    nodes: list[dict[str, Any]] = Field(default_factory=list)
    edges: list[dict[str, Any]] = Field(default_factory=list)
    recursion_depth: int = 0
    self_referential_loops: int = 0
    meta_reasoning_score: float = 0.0
    graph_density: float = 0.0


class RecursiveReasoningTopology(BaseModel):
    """Topology that captures recursive reasoning pathways and cycle detection."""

    topology_id: str
    reasoning_layers: int = 0
    recursive_paths: list[list[str]] = Field(default_factory=list)
    max_recursion_depth: int = 0
    topology_stability: float = 0.0
    cycle_detected: bool = False


class IntelligenceLineage(BaseModel):
    """Lineage tracking for intelligence derivation and propagation."""

    lineage_id: str
    source_intelligence: str
    derived_intelligences: list[str] = Field(default_factory=list)
    propagation_hops: int = 0
    lineage_hash: str = ""
    lineage_integrity_pct: float = 100.0


class AutonomousCognitionAdaptation(BaseModel):
    """Captures autonomous adaptation events within the cognition fabric."""

    adaptation_id: str
    stimulus: str
    pre_adaptation_state: str
    post_adaptation_state: str
    adaptation_speed_ms: float = 0.0
    adaptation_success: bool = False
    adaptation_signature: str = ""


class SemanticCivilizationMemory(BaseModel):
    """Semantic memory record with content snapshot hashing and retrieval metadata."""

    memory_id: str
    memory_type: str = "general"
    content_snapshot_hash: str = ""
    storage_tier: str = "hot"
    retrieval_latency_ms: float = 0.0
    memory_integrity: float = 100.0
    linked_lineages: list[str] = Field(default_factory=list)


class MultiDomainSynthesis(BaseModel):
    """Cross-domain synthesis combining insights from multiple knowledge domains."""

    synthesis_id: str
    source_domains: list[str] = Field(default_factory=list)
    synthesized_insight: str = ""
    synthesis_confidence: float = 0.0
    cross_domain_links: int = 0
    synthesis_hash: str = ""


class LongHorizonCognition(BaseModel):
    """Long-horizon cognitive projection with scenario modelling and confidence bands."""

    cognition_id: str
    forecast_horizon_days: int = 30
    projected_scenarios: list[dict[str, Any]] = Field(default_factory=list)
    confidence_bands: dict[str, float] = Field(default_factory=dict)
    long_term_stability: float = 0.0
    generated_at: datetime = Field(default_factory=datetime.utcnow)


class MetaFabricReport(BaseModel):
    """Aggregate report bundling all meta-cognition assessments."""

    report_id: str
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    meta_graph: MetaCognitionGraph
    topologies: list[RecursiveReasoningTopology] = Field(default_factory=list)
    lineages: list[IntelligenceLineage] = Field(default_factory=list)
    adaptations: list[AutonomousCognitionAdaptation] = Field(default_factory=list)
    memories: list[SemanticCivilizationMemory] = Field(default_factory=list)
    syntheses: list[MultiDomainSynthesis] = Field(default_factory=list)
    long_horizon_cognitions: list[LongHorizonCognition] = Field(default_factory=list)
    overall_cognition_score: float = 0.0
    summary: str = ""
