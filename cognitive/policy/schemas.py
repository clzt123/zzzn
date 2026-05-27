"""cognitive/policy/schemas — typed schemas for policy intelligence layer"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class PolicyReasoning(BaseModel):
    """Individual policy reasoning record with evidence and signature."""

    reasoning_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    policy_ref: str
    reasoning_type: Literal["compliance", "conflict", "propagation", "impact", "validation"] = "compliance"
    conclusion: str = ""
    confidence: float = Field(default=50.0, ge=0.0, le=100.0)
    evidence: list[str] = Field(default_factory=list)
    signature: str = ""
    version: str = "1.0.0"


class PolicyConflictAnalysis(BaseModel):
    """Conflict detection between two or more policies."""

    analysis_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    conflicting_policies: list[str] = Field(default_factory=list)
    conflict_type: Literal["direct", "transitive", "temporal", "jurisdictional"] = "direct"
    severity: Literal["low", "medium", "high", "critical"] = "medium"
    resolution_options: list[str] = Field(default_factory=list)
    impact_assessment: str = ""


class PolicyPropagationSimulation(BaseModel):
    """Simulation of policy propagation across the enterprise."""

    simulation_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    source_policy: str
    affected_regions: list[str] = Field(default_factory=list)
    propagation_path: list[list[str]] = Field(default_factory=list)
    estimated_impact_score: float = Field(default=0.0, ge=0.0, le=100.0)
    propagation_depth: int = 0


class GovernanceImpactAnalysis(BaseModel):
    """Governance change impact analysis across domains."""

    analysis_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    policy_change: str
    affected_domains: list[str] = Field(default_factory=list)
    risk_increase_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    compliance_shift: float = 0.0
    stakeholder_impact: dict[str, str] = Field(default_factory=dict)


class SemanticPolicyValidation(BaseModel):
    """Semantic validation of policy definitions."""

    validation_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    policy_ref: str
    valid: bool = True
    semantic_errors: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    ontology_version: str = "1.0.0"


class PolicyDependencyGraph(BaseModel):
    """Dependency graph between enterprise policies."""

    graph_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    nodes: list[str] = Field(default_factory=list)
    edges: list[dict] = Field(default_factory=list)
    root_policies: list[str] = Field(default_factory=list)
    leaf_policies: list[str] = Field(default_factory=list)
    cyclic_dependencies: list[list[str]] = Field(default_factory=list)


class PolicyIntelligenceReport(BaseModel):
    """Complete policy intelligence report composing all policy analysis panels."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    reasoning_records: list[PolicyReasoning] = Field(default_factory=list)
    conflict_analyses: list[PolicyConflictAnalysis] = Field(default_factory=list)
    propagation_simulations: list[PolicyPropagationSimulation] = Field(default_factory=list)
    governance_impacts: list[GovernanceImpactAnalysis] = Field(default_factory=list)
    semantic_validations: list[SemanticPolicyValidation] = Field(default_factory=list)
    dependency_graphs: list[PolicyDependencyGraph] = Field(default_factory=list)
    summary: str = ""
    overall_policy_health: float = Field(default=50.0, ge=0.0, le=100.0)
