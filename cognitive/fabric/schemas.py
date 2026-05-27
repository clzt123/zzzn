"""cognitive/fabric/schemas — typed schemas for cross-domain intelligence fabric"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class MESIntelligence(BaseModel):
    """Manufacturing Execution System intelligence fabric."""

    intelligence_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    domain: Literal["mes"] = "mes"
    production_lines_active: int = 0
    oee_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    quality_yield_pct: float = Field(default=100.0, ge=0.0, le=100.0)
    bottleneck_stations: list[str] = Field(default_factory=list)
    shutdown_risk_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    cross_domain_signals: dict[str, float] = Field(default_factory=dict)


class RCAIntelligence(BaseModel):
    """Root Cause Analysis intelligence fabric."""

    intelligence_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    domain: Literal["rca"] = "rca"
    active_investigations: int = 0
    root_causes_identified: int = 0
    mean_time_to_detect_min: float = 0.0
    recurring_patterns: list[str] = Field(default_factory=list)
    cross_domain_links: dict[str, list[str]] = Field(default_factory=dict)


class OperationalIntelligence(BaseModel):
    """Operational intelligence fabric."""

    intelligence_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    domain: Literal["operations"] = "operations"
    total_services: int = 0
    healthy_services: int = 0
    degraded_services: int = 0
    incident_rate: float = 0.0
    change_success_rate: float = Field(default=100.0, ge=0.0, le=100.0)
    mtbf_hours: float = 0.0
    mttr_minutes: float = 0.0


class GovernanceIntelligence(BaseModel):
    """Governance intelligence fabric."""

    intelligence_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    domain: Literal["governance"] = "governance"
    policies_active: int = 0
    compliance_pct: float = Field(default=100.0, ge=0.0, le=100.0)
    audit_findings_open: int = 0
    risk_register_items: int = 0
    approved_exceptions: int = 0
    pending_reviews: int = 0


class ReliabilityIntelligence(BaseModel):
    """Reliability intelligence fabric."""

    intelligence_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    domain: Literal["reliability"] = "reliability"
    overall_sla_pct: float = Field(default=100.0, ge=0.0, le=100.0)
    error_budget_remaining_pct: float = Field(default=100.0, ge=0.0, le=100.0)
    slo_violations_this_month: int = 0
    top_failing_components: list[str] = Field(default_factory=list)
    mean_time_between_failures_hours: float = 0.0


class FinancialIntelligence(BaseModel):
    """Financial intelligence fabric."""

    intelligence_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    domain: Literal["financial"] = "financial"
    monthly_spend: float = 0.0
    budget_utilization_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    cost_per_transaction: float = 0.0
    savings_identified: float = 0.0
    roi_estimate_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    waste_pct: float = Field(default=0.0, ge=0.0, le=100.0)


class SupplyChainIntelligence(BaseModel):
    """Supply chain intelligence fabric."""

    intelligence_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    domain: Literal["supply_chain"] = "supply_chain"
    active_suppliers: int = 0
    on_time_delivery_pct: float = Field(default=100.0, ge=0.0, le=100.0)
    vendor_risk_score: float = Field(default=0.0, ge=0.0, le=100.0)
    inventory_health_pct: float = Field(default=100.0, ge=0.0, le=100.0)
    disruption_probability_pct: float = Field(default=0.0, ge=0.0, le=100.0)


class CrossDomainFabricReport(BaseModel):
    """Complete cross-domain intelligence fabric report."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    mes_intelligence: list[MESIntelligence] = Field(default_factory=list)
    rca_intelligence: list[RCAIntelligence] = Field(default_factory=list)
    operational_intelligence: list[OperationalIntelligence] = Field(default_factory=list)
    governance_intelligence: list[GovernanceIntelligence] = Field(default_factory=list)
    reliability_intelligence: list[ReliabilityIntelligence] = Field(default_factory=list)
    financial_intelligence: list[FinancialIntelligence] = Field(default_factory=list)
    supply_chain_intelligence: list[SupplyChainIntelligence] = Field(default_factory=list)
    cross_domain_correlations: list[dict] = Field(default_factory=list)
    summary: str = ""
    overall_fabric_health: float = Field(default=50.0, ge=0.0, le=100.0)
