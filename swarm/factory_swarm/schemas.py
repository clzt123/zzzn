from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

PREFIX = "SFS"


def _make_id(prefix: str) -> str:
    return f"{PREFIX}-{prefix}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"


class FederatedLearningRound(BaseModel):
    __version__: str = "1.0.0"

    round_id: str = Field(default_factory=lambda: _make_id("FL"))
    factory_count: int = Field(default=0, ge=0)
    model_updates: list[str] = Field(default_factory=list)
    aggregation_method: str = Field(default="")
    round_accuracy: float = Field(default=0.0, ge=0.0, le=1.0)
    privacy_budget: float = Field(default=0.0, ge=0.0)
    learning_round_hash: str = Field(default="")


class CrossFactoryPattern(BaseModel):
    __version__: str = "1.0.0"

    pattern_id: str = Field(default_factory=lambda: _make_id("CP"))
    source_factories: list[str] = Field(default_factory=list)
    target_factories: list[str] = Field(default_factory=list)
    pattern_signature: str = Field(default="")
    propagation_confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    pattern_hash: str = Field(default="")


class FederatedRCAIntelligence(BaseModel):
    __version__: str = "1.0.0"

    rca_id: str = Field(default_factory=lambda: _make_id("FR"))
    contributing_factories: list[str] = Field(default_factory=list)
    root_cause_candidates: list[str] = Field(default_factory=list)
    federated_confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    rca_convergence: float = Field(default=0.0, ge=0.0, le=1.0)
    rca_hash: str = Field(default="")


class RegionalAnomalyCorrelation(BaseModel):
    __version__: str = "1.0.0"

    correlation_id: str = Field(default_factory=lambda: _make_id("RA"))
    region: str = Field(default="")
    factories_in_region: list[str] = Field(default_factory=list)
    anomaly_types: list[str] = Field(default_factory=list)
    correlation_strength: float = Field(default=0.0, ge=0.0, le=1.0)
    significance_level: float = Field(default=0.0, ge=0.0, le=1.0)
    correlation_hash: str = Field(default="")


class SwarmReliabilityOptimization(BaseModel):
    __version__: str = "1.0.0"

    optimization_id: str = Field(default_factory=lambda: _make_id("SR"))
    factory_reliabilities: list[float] = Field(default_factory=list)
    swarm_reliability: float = Field(default=0.0, ge=0.0, le=1.0)
    optimization_gain: float = Field(default=0.0, ge=0.0, le=1.0)
    optimization_hash: str = Field(default="")


class SwarmKnowledgeGraph(BaseModel):
    __version__: str = "1.0.0"

    graph_id: str = Field(default_factory=lambda: _make_id("SK"))
    nodes: list[str] = Field(default_factory=list)
    edges: list[str] = Field(default_factory=list)
    graph_density: float = Field(default=0.0, ge=0.0, le=1.0)
    knowledge_coverage: float = Field(default=0.0, ge=0.0, le=1.0)
    graph_hash: str = Field(default="")


class FactoryNeighborTopology(BaseModel):
    __version__: str = "1.0.0"

    topology_id: str = Field(default_factory=lambda: _make_id("FN"))
    factory_nodes: list[str] = Field(default_factory=list)
    neighbor_links: list[str] = Field(default_factory=list)
    topology_stability: float = Field(default=0.0, ge=0.0, le=1.0)
    communication_latency: float = Field(default=0.0, ge=0.0)
    topology_hash: str = Field(default="")


class FactorySwarmReport(BaseModel):
    __version__: str = "1.0.0"

    report_id: str = Field(default_factory=lambda: f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}")
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    federated_learning: Optional[FederatedLearningRound] = None
    cross_factory_pattern: Optional[CrossFactoryPattern] = None
    federated_rca: Optional[FederatedRCAIntelligence] = None
    region_anomaly: Optional[RegionalAnomalyCorrelation] = None
    reliability_optimization: Optional[SwarmReliabilityOptimization] = None
    knowledge_graph: Optional[SwarmKnowledgeGraph] = None
    factory_topology: Optional[FactoryNeighborTopology] = None
    overall_swarm_score: float = Field(default=0.0, ge=0.0, le=1.0)
    summary: str = Field(default="")
