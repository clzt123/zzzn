"""neural/fabric/schemas — Pydantic v2 schemas for neural fabric"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class EnterpriseSemanticGraph(BaseModel):
    """Enterprise-wide semantic graph connecting all intelligence nodes."""

    __version__: str = "1.0.0"

    id: str = Field(default_factory=lambda: uuid.uuid4().hex)
    graph_name: str = "enterprise-semantic-graph"
    nodes: list[dict] = Field(default_factory=list)
    edges: list[dict] = Field(default_factory=list)
    total_nodes: int = 0
    total_edges: int = 0
    semantic_density: float = Field(default=0.0, ge=0.0, le=1.0)
    graph_health: Literal["healthy", "degraded", "fragmented"] = "healthy"
    created_at: datetime = Field(default_factory=datetime.utcnow)


class FederatedIntelligenceMemory(BaseModel):
    """Federated intelligence memory across regions with tenant isolation."""

    __version__: str = "1.0.0"

    id: str = Field(default_factory=lambda: uuid.uuid4().hex)
    memory_name: str = "federated-intelligence-memory"
    regions: list[str] = Field(default_factory=list)
    tenant_count: int = 0
    isolated_tenants: list[str] = Field(default_factory=list)
    shared_intelligence: list[dict] = Field(default_factory=list)
    region_health: dict[str, str] = Field(default_factory=dict)
    federation_status: Literal["connected", "partial", "disconnected"] = "connected"
    total_memory_entries: int = 0
    last_sync_at: datetime = Field(default_factory=datetime.utcnow)


class CrossDomainReasoningGraph(BaseModel):
    """Cross-domain reasoning connecting MES, RCA, ops, and governance nodes."""

    __version__: str = "1.0.0"

    id: str = Field(default_factory=lambda: uuid.uuid4().hex)
    graph_name: str = "cross-domain-reasoning-graph"
    mes_nodes: list[dict] = Field(default_factory=list)
    rca_nodes: list[dict] = Field(default_factory=list)
    ops_nodes: list[dict] = Field(default_factory=list)
    governance_nodes: list[dict] = Field(default_factory=list)
    cross_domain_edges: list[dict] = Field(default_factory=list)
    reasoning_depth: int = 0
    domain_count: int = 4
    coverage_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    reasoning_status: Literal["complete", "incomplete", "stale"] = "complete"
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class OperationalCognitionMesh(BaseModel):
    """Operational cognition mesh connecting real-time ops intelligence."""

    __version__: str = "1.0.0"

    id: str = Field(default_factory=lambda: uuid.uuid4().hex)
    mesh_name: str = "operational-cognition-mesh"
    active_services: int = 0
    cognitive_nodes: list[dict] = Field(default_factory=list)
    ops_intelligence: list[dict] = Field(default_factory=list)
    real_time_connections: int = 0
    latency_ms: float = 0.0
    mesh_health: Literal["healthy", "degraded", "critical"] = "healthy"
    throughput_per_second: float = 0.0
    last_pulse_at: datetime = Field(default_factory=datetime.utcnow)


class StrategicIntelligenceLink(BaseModel):
    """Links strategic intelligence across business units."""

    __version__: str = "1.0.0"

    id: str = Field(default_factory=lambda: uuid.uuid4().hex)
    link_name: str = "strategic-intelligence-link"
    business_units: list[str] = Field(default_factory=list)
    link_count: int = 0
    strategic_mappings: list[dict] = Field(default_factory=list)
    cross_bu_intelligence: list[dict] = Field(default_factory=list)
    alignment_score: float = Field(default=0.0, ge=0.0, le=100.0)
    linkage_status: Literal["aligned", "misaligned", "disconnected"] = "aligned"
    last_linked_at: datetime = Field(default_factory=datetime.utcnow)


class SemanticLineagePropagation(BaseModel):
    """Semantic lineage propagation across the neural fabric."""

    __version__: str = "1.0.0"

    id: str = Field(default_factory=lambda: uuid.uuid4().hex)
    lineage_name: str = "semantic-lineage-propagation"
    source_entity: str = ""
    target_entities: list[str] = Field(default_factory=list)
    propagation_paths: list[dict] = Field(default_factory=list)
    lineage_depth: int = 0
    propagation_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    propagation_status: Literal["propagating", "complete", "stalled"] = "propagating"
    started_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: datetime | None = None


class OntologyVersion(BaseModel):
    """Semantic ontology versioning with semver support."""

    __version__: str = "1.0.0"

    id: str = Field(default_factory=lambda: uuid.uuid4().hex)
    ontology_name: str = "neural-fabric-ontology"
    major: int = 1
    minor: int = 0
    patch: int = 0
    semver: str = "1.0.0"
    changelog: list[str] = Field(default_factory=list)
    breaking_changes: bool = False
    compatible_versions: list[str] = Field(default_factory=list)
    versioned_at: datetime = Field(default_factory=datetime.utcnow)
    previous_version: str | None = None


class NeuralFabricReport(BaseModel):
    """Complete neural fabric intelligence report composing all components."""

    __version__: str = "1.0.0"

    report_id: str
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    semantic_graph: EnterpriseSemanticGraph | None = None
    federated_memory: FederatedIntelligenceMemory | None = None
    reasoning_graph: CrossDomainReasoningGraph | None = None
    ops_cognition_mesh: OperationalCognitionMesh | None = None
    strategic_link: StrategicIntelligenceLink | None = None
    lineage_propagation: SemanticLineagePropagation | None = None
    ontology_version: OntologyVersion | None = None
    overall_status: Literal["healthy", "warning", "critical"] = "healthy"
    summary: str = ""
