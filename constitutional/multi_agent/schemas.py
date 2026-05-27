"""Pydantic v2 schemas for the constitutional multi-agent coordination framework."""
from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import uuid4

from pydantic import BaseModel, Field


def _utcnow() -> datetime:
    return datetime.utcnow()


def _make_id(prefix: str = "CMA") -> str:
    return f"{prefix}-{uuid4().hex[:12]}"


# ---------------------------------------------------------------------------
# 1. MultiAgentConstitutionalCoordination
# ---------------------------------------------------------------------------


class MultiAgentConstitutionalCoordination(BaseModel):
    coordination_id: str = Field(default_factory=lambda: _make_id("CMA-CO"))
    participating_agents: list[str] = Field(default_factory=list)
    coordination_protocol: str = Field(default="")
    consensus_threshold: float = Field(default=0.0, ge=0, le=1)
    current_consensus_level: float = Field(default=0.0, ge=0, le=1)
    voting_round: int = Field(default=0, ge=0)
    deadlock_detected: bool = Field(default=False)
    coordination_effectiveness: float = Field(default=0.0, ge=0, le=1)
    coordination_hash: str = Field(default="")


# ---------------------------------------------------------------------------
# 2. AgentNegotiationProtocol
# ---------------------------------------------------------------------------


class AgentNegotiationProtocol(BaseModel):
    negotiation_id: str = Field(default_factory=lambda: _make_id("CMA-NG"))
    initiating_agent: str = Field(default="")
    target_agent: str = Field(default="")
    proposal_summary: str = Field(default="")
    counter_proposals: list[str] = Field(default_factory=list)
    accepted: bool = Field(default=False)
    negotiation_rounds: int = Field(default=0, ge=0)
    compromise_score: float = Field(default=0.0, ge=0, le=1)
    negotiation_hash: str = Field(default="")


# ---------------------------------------------------------------------------
# 3. ConflictArbitrationRecord
# ---------------------------------------------------------------------------


class ConflictArbitrationRecord(BaseModel):
    arbitration_id: str = Field(default_factory=lambda: _make_id("CMA-AR"))
    conflicting_agents: list[str] = Field(default_factory=list)
    conflict_type: str = Field(default="")
    arbitration_rule_applied: str = Field(default="")
    resolution_accepted: bool = Field(default=False)
    appeal_count: int = Field(default=0, ge=0)
    arbitration_confidence: float = Field(default=0.0, ge=0, le=1)
    precedent_cited: list[str] = Field(default_factory=list)
    arbitration_hash: str = Field(default="")


# ---------------------------------------------------------------------------
# 4. ConstitutionalInheritanceNetwork
# ---------------------------------------------------------------------------


class ConstitutionalInheritanceNetwork(BaseModel):
    network_id: str = Field(default_factory=lambda: _make_id("CMA-CI"))
    root_constitution_id: str = Field(default="")
    inherited_constitutions: list[str] = Field(default_factory=list)
    inheritance_depth: int = Field(default=0, ge=0)
    amendment_propagation_status: str = Field(default="")
    fork_count: int = Field(default=0, ge=0)
    merge_count: int = Field(default=0, ge=0)
    network_coherence: float = Field(default=0.0, ge=0, le=1)
    network_hash: str = Field(default="")


# ---------------------------------------------------------------------------
# 5. VerifiableGovernanceConsistency
# ---------------------------------------------------------------------------


class VerifiableGovernanceConsistency(BaseModel):
    consistency_id: str = Field(default_factory=lambda: _make_id("CMA-VC"))
    governance_domains: list[str] = Field(default_factory=list)
    consistency_score: float = Field(default=0.0, ge=0, le=1)
    violation_count: int = Field(default=0, ge=0)
    cross_referenced_articles: list[str] = Field(default_factory=list)
    verification_method: str = Field(default="")
    audit_trail_complete: bool = Field(default=False)
    zk_proof_hash: str = Field(default="")
    consistency_hash: str = Field(default="")


# ---------------------------------------------------------------------------
# 6. AgentSovereigntyBoundary
# ---------------------------------------------------------------------------


class AgentSovereigntyBoundary(BaseModel):
    boundary_id: str = Field(default_factory=lambda: _make_id("CMA-SB"))
    agent_identifier: str = Field(default="")
    sovereignty_domain: str = Field(default="")
    boundary_rules: list[str] = Field(default_factory=list)
    intrusion_detected: bool = Field(default=False)
    sovereignty_violation_count: int = Field(default=0, ge=0)
    boundary_enforcement_level: float = Field(default=0.0, ge=0, le=1)
    cross_boundary_requests: int = Field(default=0, ge=0)
    boundary_hash: str = Field(default="")


# ---------------------------------------------------------------------------
# 7. CollectiveDecisionTrace
# ---------------------------------------------------------------------------


class CollectiveDecisionTrace(BaseModel):
    __version__: str = "1.0.0"

    trace_id: str = Field(default_factory=lambda: _make_id("CMA-CD"))
    decision_topic: str = Field(default="")
    voting_agents: list[str] = Field(default_factory=list)
    votes_for: int = Field(default=0, ge=0)
    votes_against: int = Field(default=0, ge=0)
    abstentions: int = Field(default=0, ge=0)
    decision_rationale: str = Field(default="")
    decision_timestamp: str = Field(default="")
    trace_hash: str = Field(default="")


# ---------------------------------------------------------------------------
# 8. MultiAgentGovernanceReport
# ---------------------------------------------------------------------------


class MultiAgentGovernanceReport(BaseModel):
    __version__: str = "1.0.0"

    report_id: str = Field(default="")
    coordination: Optional[MultiAgentConstitutionalCoordination] = Field(default=None)
    negotiation: Optional[AgentNegotiationProtocol] = Field(default=None)
    arbitration: Optional[ConflictArbitrationRecord] = Field(default=None)
    inheritance_network: Optional[ConstitutionalInheritanceNetwork] = Field(default=None)
    consistency: Optional[VerifiableGovernanceConsistency] = Field(default=None)
    sovereignty: Optional[AgentSovereigntyBoundary] = Field(default=None)
    decision_trace: Optional[CollectiveDecisionTrace] = Field(default=None)
    overall_multi_agent_score: float = Field(default=0.0, ge=0, le=1)
    summary: str = Field(default="")
    generated_at: datetime = Field(default_factory=_utcnow)
