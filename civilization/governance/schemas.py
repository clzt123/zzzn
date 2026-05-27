"""Governance schemas — Pydantic v2 BaseModel classes for civilization governance."""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

PREFIX = "CVG"


class CivilizationConstitution(BaseModel):
    __version__: str = "1.0.0"
    constitution_id: str = Field(default_factory=lambda: f"{PREFIX}-CONST-{uuid.uuid4().hex[:8]}")
    articles: list[str] = Field(default_factory=list)
    ratified_regions: int = Field(default=0)
    amendment_count: int = Field(default=0)
    stability_score: float = Field(default=0.0)
    is_active: bool = Field(default=True)
    lineage_hash: str = Field(default="")


class SovereignEthicsLattice(BaseModel):
    __version__: str = "1.0.0"
    ethics_id: str = Field(default_factory=lambda: f"{PREFIX}-ETHICS-{uuid.uuid4().hex[:8]}")
    ethical_principles: list[str] = Field(default_factory=list)
    conflict_resolution_rules: list[str] = Field(default_factory=list)
    ethical_coverage_pct: float = Field(default=0.0)
    lattice_stability: float = Field(default=0.0)


class AutonomousLaw(BaseModel):
    __version__: str = "1.0.0"
    law_id: str = Field(default_factory=lambda: f"{PREFIX}-LAW-{uuid.uuid4().hex[:8]}")
    law_name: str = Field(default="")
    jurisdiction: str = Field(default="")
    auto_propagated: bool = Field(default=False)
    propagation_signature: str = Field(default="")
    enforcement_status: str = Field(default="pending")


class TreatyReasoning(BaseModel):
    __version__: str = "1.0.0"
    treaty_id: str = Field(default_factory=lambda: f"{PREFIX}-TREATY-{uuid.uuid4().hex[:8]}")
    participating_regions: list[str] = Field(default_factory=list)
    treaty_terms: list[str] = Field(default_factory=list)
    reasoning_chain: list[str] = Field(default_factory=list)
    agreement_probability: float = Field(default=0.0)


class PolicyHarmonization(BaseModel):
    __version__: str = "1.0.0"
    harmonization_id: str = Field(default_factory=lambda: f"{PREFIX}-HARMON-{uuid.uuid4().hex[:8]}")
    source_policies: list[str] = Field(default_factory=list)
    harmonized_policy: str = Field(default="")
    conflict_resolved: bool = Field(default=False)
    harmonization_score: float = Field(default=0.0)


class InterRegionNegotiation(BaseModel):
    __version__: str = "1.0.0"
    negotiation_id: str = Field(default_factory=lambda: f"{PREFIX}-NEG-{uuid.uuid4().hex[:8]}")
    region_a: str = Field(default="")
    region_b: str = Field(default="")
    negotiation_topic: str = Field(default="")
    resolution_status: str = Field(default="pending")
    signed_agreement_hash: str = Field(default="")


class CivilizationLedgerRecord(BaseModel):
    __version__: str = "1.0.0"
    ledger_id: str = Field(default_factory=lambda: f"{PREFIX}-LEDGER-{uuid.uuid4().hex[:8]}")
    entry_type: str = Field(default="")
    content_hash: str = Field(default="")
    previous_hash: str = Field(default="")
    signature: str = Field(default="")
    immutable_proof: str = Field(default="")


class CivilizationGovernanceReport(BaseModel):
    __version__: str = "1.0.0"
    report_id: str = Field(
        default_factory=lambda: f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    constitution: Optional[CivilizationConstitution] = None
    ethics_lattice: Optional[SovereignEthicsLattice] = None
    autonomous_laws: list[AutonomousLaw] = Field(default_factory=list)
    treaties: list[TreatyReasoning] = Field(default_factory=list)
    harmonizations: list[PolicyHarmonization] = Field(default_factory=list)
    negotiations: list[InterRegionNegotiation] = Field(default_factory=list)
    ledger_records: list[CivilizationLedgerRecord] = Field(default_factory=list)
    overall_civilization_score: float = Field(default=0.0)
    summary: str = Field(default="")
