"""cognitive/decision/schemas — typed schemas for cognitive decision layer"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class CognitiveDecision(BaseModel):
    """Individual cognitive decision record with explainability and lineage."""

    decision_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    decision_type: Literal["prioritization", "recovery", "tradeoff", "cost_benefit", "governance", "ranking"] = "prioritization"
    decision_label: str = ""
    inputs_summary: str = ""
    selected_option: str = ""
    confidence: float = Field(default=50.0, ge=0.0, le=100.0)
    rationale: str = ""
    lineage_ref: str = ""
    policy_constraints_applied: list[str] = Field(default_factory=list)


class DecisionLineage(BaseModel):
    """Immutable lineage tracking for every cognitive decision."""

    lineage_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    decision_ref: str
    parent_lineage: str | None = None
    input_snapshot_hash: str = ""
    path_length: int = 0
    branching_factor: int = 0
    node_ids: list[str] = Field(default_factory=list)
    content_address: str = ""


class ConfidenceBreakdown(BaseModel):
    """Decomposed confidence factors for a cognitive decision."""

    model_config = {"protected_namespaces": ()}

    breakdown_id: str
    __version__: str = "1.0.0"

    decision_ref: str
    data_quality_score: float = Field(default=50.0, ge=0.0, le=100.0)
    model_certainty: float = Field(default=50.0, ge=0.0, le=100.0)
    historical_accuracy: float = Field(default=50.0, ge=0.0, le=100.0)
    environmental_stability: float = Field(default=50.0, ge=0.0, le=100.0)
    composite_confidence: float = Field(default=50.0, ge=0.0, le=100.0)


class PolicyConstraint(BaseModel):
    """Policy constraint applied to cognitive decision-making."""

    constraint_id: str
    __version__: str = "1.0.0"

    policy_ref: str
    constraint_type: Literal["hard", "soft", "advisory"] = "soft"
    applies_to_decision_type: str = ""
    rule: str = ""
    penalty_for_violation: str = ""


class RecommendedActionPlan(BaseModel):
    """Recommended action plan derived from a cognitive decision."""

    plan_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    decision_ref: str
    actions: list[dict] = Field(default_factory=list)
    estimated_time_to_recovery: float = 0.0
    risk_of_action: float = Field(default=0.0, ge=0.0, le=100.0)
    fallback_plan: str | None = None


class DecisionExplanation(BaseModel):
    """Human-readable explanation of a cognitive decision."""

    explanation_id: str
    __version__: str = "1.0.0"

    decision_ref: str
    natural_language: str = ""
    key_factors: list[str] = Field(default_factory=list)
    tradeoffs_considered: list[str] = Field(default_factory=list)
    alternatives_rejected: list[str] = Field(default_factory=list)


class DecisionReplay(BaseModel):
    """Replayable decision record for audit and verification."""

    replay_id: str
    __version__: str = "1.0.0"

    decision_ref: str
    seed: int = 0
    input_snapshot: dict = Field(default_factory=dict)
    output_snapshot: dict = Field(default_factory=dict)
    deterministic: bool = False
    replayed_at: datetime | None = None


class CognitiveDecisionReport(BaseModel):
    """Complete cognitive decision report composing all decision panels."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    decisions: list[CognitiveDecision] = Field(default_factory=list)
    lineages: list[DecisionLineage] = Field(default_factory=list)
    confidence_breakdowns: list[ConfidenceBreakdown] = Field(default_factory=list)
    policy_constraints: list[PolicyConstraint] = Field(default_factory=list)
    action_plans: list[RecommendedActionPlan] = Field(default_factory=list)
    explanations: list[DecisionExplanation] = Field(default_factory=list)
    replays: list[DecisionReplay] = Field(default_factory=list)
    summary: str = ""
    overall_confidence: float = Field(default=50.0, ge=0.0, le=100.0)
