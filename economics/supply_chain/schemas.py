from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

PREFIX = "ESC"


def _make_id(prefix: str) -> str:
    return f"{PREFIX}-{prefix}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"


def _make_hash(*parts: str) -> str:
    return hashlib.sha256("|".join(parts).encode()).hexdigest()


class SupplyChainRiskAssessment(BaseModel):
    __version__: str = "1.0.0"
    assessment_id: str = Field(default_factory=lambda: _make_id("SR"))
    risk_category: str = Field(default="")
    risk_score: float = Field(default=0.0, ge=0.0, le=1.0)
    affected_suppliers: list[str] = Field(default_factory=list)
    mitigation_strategies: list[str] = Field(default_factory=list)
    risk_hash: str = Field(default="")


class CostDynamicOptimization(BaseModel):
    __version__: str = "1.0.0"
    optimization_id: str = Field(default_factory=lambda: _make_id("CO"))
    cost_category: str = Field(default="")
    cost_before: float = Field(default=0.0, ge=0.0)
    cost_after: float = Field(default=0.0, ge=0.0)
    savings_percentage: float = Field(default=0.0, ge=0.0, le=1.0)
    optimization_hash: str = Field(default="")


class SupplierBehaviorPrediction(BaseModel):
    __version__: str = "1.0.0"
    prediction_id: str = Field(default_factory=lambda: _make_id("SB"))
    supplier_id: str = Field(default="")
    predicted_reliability: float = Field(default=0.0, ge=0.0, le=1.0)
    predicted_delivery_time: float = Field(default=0.0, ge=0.0)
    behavior_confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    prediction_hash: str = Field(default="")


class GlobalInventoryLinkage(BaseModel):
    __version__: str = "1.0.0"
    linkage_id: str = Field(default_factory=lambda: _make_id("GI"))
    linked_warehouses: list[str] = Field(default_factory=list)
    inventory_sync_score: float = Field(default=0.0, ge=0.0, le=1.0)
    stockout_risk: float = Field(default=0.0, ge=0.0, le=1.0)
    linkage_hash: str = Field(default="")


class EconomicShockSimulation(BaseModel):
    __version__: str = "1.0.0"
    simulation_id: str = Field(default_factory=lambda: _make_id("ES"))
    shock_type: str = Field(default="")
    shock_magnitude: float = Field(default=0.0, ge=0.0, le=1.0)
    impacted_nodes: list[str] = Field(default_factory=list)
    recovery_time_estimate: float = Field(default=0.0, ge=0.0)
    simulation_hash: str = Field(default="")


class ProcurementStrategy(BaseModel):
    __version__: str = "1.0.0"
    strategy_id: str = Field(default_factory=lambda: _make_id("PS"))
    strategy_name: str = Field(default="")
    cost_efficiency: float = Field(default=0.0, ge=0.0, le=1.0)
    supplier_diversification: float = Field(default=0.0, ge=0.0, le=1.0)
    lead_time_reduction: float = Field(default=0.0, ge=0.0, le=1.0)
    strategy_hash: str = Field(default="")


class LogisticsResilienceMetric(BaseModel):
    __version__: str = "1.0.0"
    metric_id: str = Field(default_factory=lambda: _make_id("LR"))
    transport_mode: str = Field(default="")
    resilience_score: float = Field(default=0.0, ge=0.0, le=1.0)
    disruption_recovery_hours: float = Field(default=0.0, ge=0.0)
    alternative_routes: int = Field(default=0, ge=0)
    logistics_hash: str = Field(default="")


class SupplyChainReport(BaseModel):
    __version__: str = "1.0.0"
    report_id: str = Field(default_factory=lambda: _make_id(""))
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    risk_assessment: Optional[SupplyChainRiskAssessment] = None
    cost_optimization: Optional[CostDynamicOptimization] = None
    supplier_prediction: Optional[SupplierBehaviorPrediction] = None
    inventory_linkage: Optional[GlobalInventoryLinkage] = None
    shock_simulation: Optional[EconomicShockSimulation] = None
    procurement_strategy: Optional[ProcurementStrategy] = None
    logistics_resilience: Optional[LogisticsResilienceMetric] = None
    overall_supply_chain_score: float = Field(default=0.0, ge=0.0, le=1.0)
    summary: str = Field(default="")
