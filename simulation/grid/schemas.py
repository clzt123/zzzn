"""simulation/grid/schemas — typed schemas for simulation grid framework"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class EnterpriseScaleReplay(BaseModel):
    """Enterprise-scale deterministic replay record for grid simulation."""

    __version__: str = "1.0.0"
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    replay_hash: str = ""
    seed: int = 0
    immutable_manifest: str = ""

    scale_factor: float = Field(default=1.0, ge=0.0)
    deployment_count: int = Field(default=0, ge=0)
    global_regions: int = Field(default=0, ge=0)
    consistency_score: float = Field(default=100.0, ge=0.0, le=100.0)
    deterministic: bool = False
    outputs_match: bool = True


class InfrastructureReplay(BaseModel):
    """Infrastructure change replay record for grid simulation."""

    __version__: str = "1.0.0"
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    replay_hash: str = ""
    seed: int = 0
    immutable_manifest: str = ""

    resource_type: str = ""
    change_type: str = ""
    recovery_time_ms: float = Field(default=0.0, ge=0.0)
    dependency_count: int = Field(default=0, ge=0)
    change_hash: str = ""
    rollback_safe: bool = True


class GovernanceReplay(BaseModel):
    """Governance decision replay record with lineage tracking for grid simulation."""

    __version__: str = "1.0.0"
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    replay_hash: str = ""
    seed: int = 0
    immutable_manifest: str = ""

    policy_id: str = ""
    decision_type: str = ""
    compliance_status: str = "compliant"
    lineage_hash: str = ""
    audit_match: bool = True
    approval_chain: list[str] = Field(default_factory=list)


class SovereigntyReplay(BaseModel):
    """Sovereignty operation replay record for audit in grid simulation."""

    __version__: str = "1.0.0"
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    replay_hash: str = ""
    seed: int = 0
    immutable_manifest: str = ""

    region_code: str = ""
    data_sovereignty_check: str = "passed"
    jurisdiction: str = ""
    audit_trail: str = ""
    boundary_respected: bool = True
    compliance_match: bool = True


class RegionalReplay(BaseModel):
    """Regional scenario replay record for grid simulation."""

    __version__: str = "1.0.0"
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    replay_hash: str = ""
    seed: int = 0
    immutable_manifest: str = ""

    region_id: str = ""
    latency_ms: float = Field(default=0.0, ge=0.0)
    throughput_mbps: float = Field(default=0.0, ge=0.0)
    availability_pct: float = Field(default=100.0, ge=0.0, le=100.0)
    health_score: float = Field(default=100.0, ge=0.0, le=100.0)
    score_match: bool = True


class CrossDomainReplay(BaseModel):
    """Cross-domain replay record connecting multiple domains for grid simulation."""

    __version__: str = "1.0.0"
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    replay_hash: str = ""
    seed: int = 0
    immutable_manifest: str = ""

    source_domain: str = ""
    target_domain: str = ""
    integration_points: int = Field(default=0, ge=0)
    coupling_score: float = Field(default=0.0, ge=0.0, le=100.0)
    bridge_hash: str = ""
    domain_match: bool = True


class NeuralGraphReplay(BaseModel):
    """Neural graph evolution replay record for grid simulation."""

    __version__: str = "1.0.0"
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    replay_hash: str = ""
    seed: int = 0
    immutable_manifest: str = ""

    graph_id: str = ""
    node_count: int = Field(default=0, ge=0)
    edge_count: int = Field(default=0, ge=0)
    evolution_step: int = Field(default=0, ge=0)
    topology_hash: str = ""
    graph_match: bool = True


class SimulationGridReport(BaseModel):
    """Complete simulation grid report composing all replay results."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    enterprise_data: list[EnterpriseScaleReplay] = Field(default_factory=list)
    infrastructure_data: list[InfrastructureReplay] = Field(default_factory=list)
    governance_data: list[GovernanceReplay] = Field(default_factory=list)
    sovereignty_data: list[SovereigntyReplay] = Field(default_factory=list)
    regional_data: list[RegionalReplay] = Field(default_factory=list)
    cross_domain_data: list[CrossDomainReplay] = Field(default_factory=list)
    neural_graph_data: list[NeuralGraphReplay] = Field(default_factory=list)

    summary: str = ""
    overall_score: float = Field(default=100.0, ge=0.0, le=100.0)
    total_replays: int = Field(default=0, ge=0)
