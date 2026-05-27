"""Pydantic v2 schemas for the Intelligence Ecosystem."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class FederatedIntelligenceEcology(BaseModel):
    """Represents a federated intelligence ecology with diversity and health metrics."""

    ecology_id: str = Field(default_factory=lambda: "ECO-00000000")
    federated_entities: int = Field(default=0)
    intelligence_diversity_index: float = Field(default=0.0)
    cross_entity_flow_rate: float = Field(default=0.0)
    ecological_health: float = Field(default=0.0)
    tenant_isolation_pct: float = Field(default=0.0)


class CrossEnterpriseCognition(BaseModel):
    """Represents a cross-enterprise cognition exchange with trust score."""

    cognition_id: str = Field(default_factory=lambda: "COG-00000000")
    source_enterprise: str = Field(default="")
    target_enterprise: str = Field(default="")
    cognition_type: str = Field(default="")
    shared_intelligence_hash: str = Field(default="")
    propagation_trust_score: float = Field(default=0.0)


class AdaptiveIntelligenceEvolution(BaseModel):
    """Represents an adaptive intelligence evolution with fitness tracking."""

    evolution_id: str = Field(default_factory=lambda: "EVO-00000000")
    base_capability: str = Field(default="")
    evolved_capability: str = Field(default="")
    evolution_rate: float = Field(default=0.0)
    fitness_score: float = Field(default=0.0)
    generation_count: int = Field(default=0)
    mutation_signature: str = Field(default="")


class EcosystemEquilibrium(BaseModel):
    """Represents ecosystem equilibrium with stability analysis."""

    equilibrium_id: str = Field(default_factory=lambda: "EQB-00000000")
    ecosystem_size: int = Field(default=0)
    equilibrium_score: float = Field(default=0.0)
    perturbation_count: int = Field(default=0)
    recovery_time_ms: float = Field(default=0.0)
    stability_margin: float = Field(default=0.0)


class KnowledgeBiodiversity(BaseModel):
    """Represents knowledge biodiversity across domains."""

    biodiversity_id: str = Field(default_factory=lambda: "BIO-00000000")
    knowledge_domains: list[str] = Field(default_factory=list)
    domain_distribution: dict[str, float] = Field(default_factory=dict)
    biodiversity_index: float = Field(default=0.0)
    at_risk_domains: list[str] = Field(default_factory=list)


class EcosystemEntropy(BaseModel):
    """Monitors ecosystem entropy levels and trends."""

    entropy_id: str = Field(default_factory=lambda: "ENT-00000000")
    entropy_level: float = Field(default=0.0)
    entropy_trend: str = Field(default="stable")
    contributing_factors: list[str] = Field(default_factory=list)
    mitigation_actions: list[str] = Field(default_factory=list)
    monitored_at: datetime = Field(default_factory=lambda: datetime.utcnow())


class CivilizationCoordination(BaseModel):
    """Represents civilization-level coordination metrics."""

    coordination_id: str = Field(default_factory=lambda: "CRD-00000000")
    coordinating_entities: int = Field(default=0)
    coordination_protocol: str = Field(default="")
    sync_latency_ms: float = Field(default=0.0)
    coordination_health: float = Field(default=0.0)
    conflict_resolution_rate: float = Field(default=0.0)


class IntelligenceEcosystemReport(BaseModel):
    """Aggregate report of the entire intelligence ecosystem state."""

    report_id: str = Field(default_factory=lambda: "IEC-00000000")
    generated_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    ecology: FederatedIntelligenceEcology = Field(default_factory=FederatedIntelligenceEcology)
    cross_enterprise_cognitions: list[CrossEnterpriseCognition] = Field(default_factory=list)
    evolutions: list[AdaptiveIntelligenceEvolution] = Field(default_factory=list)
    equilibria: list[EcosystemEquilibrium] = Field(default_factory=list)
    biodiversities: list[KnowledgeBiodiversity] = Field(default_factory=list)
    entropies: list[EcosystemEntropy] = Field(default_factory=list)
    coordinations: list[CivilizationCoordination] = Field(default_factory=list)
    overall_ecosystem_score: float = Field(default=0.0)
    summary: str = Field(default="")
