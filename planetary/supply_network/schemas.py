from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

PREFIX = "PSN"


def _make_id(prefix: str) -> str:
    return f"{PREFIX}-{prefix}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"


def _make_hash(*parts: str) -> str:
    return hashlib.sha256("|".join(parts).encode()).hexdigest()


class GeopoliticalShockPropagation(BaseModel):
    __version__: str = "1.0.0"
    shock_propagation_id: str = Field(default_factory=lambda: _make_id("GS"))
    source_region: str = Field(default="")
    affected_regions: list[str] = Field(default_factory=list)
    propagation_speed: float = Field(default=0.0, ge=0, le=1)
    disruption_magnitude: float = Field(default=0.0, ge=0, le=1)
    cascading_depth: int = Field(default=0, ge=0)
    trade_route_impact_pct: float = Field(default=0.0, ge=0, le=1)
    recovery_timeline_days: int = Field(default=0, ge=0)
    confidence_interval_lower: float = Field(default=0.0)
    confidence_interval_upper: float = Field(default=0.0)
    shock_hash: str = Field(default="")


class RegionalRiskCorrelation(BaseModel):
    __version__: str = "1.0.0"
    correlation_id: str = Field(default_factory=lambda: _make_id("RR"))
    region_a: str = Field(default="")
    region_b: str = Field(default="")
    correlation_coefficient: float = Field(default=0.0, ge=-1, le=1)
    shared_supply_nodes: list[str] = Field(default_factory=list)
    risk_transmission_lag_days: int = Field(default=0, ge=0)
    statistical_significance_p_value: float = Field(default=0.0)
    correlation_confidence: float = Field(default=0.0, ge=0, le=1)
    correlation_hash: str = Field(default="")


class GlobalInventoryDynamicBalance(BaseModel):
    __version__: str = "1.0.0"
    balance_id: str = Field(default_factory=lambda: _make_id("GI"))
    inventory_nodes: list[str] = Field(default_factory=list)
    current_balance_score: float = Field(default=0.0, ge=0, le=1)
    optimal_reallocation_plan: list[str] = Field(default_factory=list)
    stockout_risk_pct: float = Field(default=0.0, ge=0, le=1)
    surplus_regions: list[str] = Field(default_factory=list)
    deficit_regions: list[str] = Field(default_factory=list)
    rebalancing_cost_estimate: float = Field(default=0.0, ge=0)
    balance_hash: str = Field(default="")


class MultiContinentFederationOptimization(BaseModel):
    __version__: str = "1.0.0"
    federation_id: str = Field(default_factory=lambda: _make_id("MF"))
    participating_continents: list[str] = Field(default_factory=list)
    optimization_objective: str = Field(default="")
    current_efficiency: float = Field(default=0.0, ge=0, le=1)
    optimized_efficiency: float = Field(default=0.0, ge=0, le=1)
    efficiency_gain_pct: float = Field(default=0.0)
    trade_barrier_impact: float = Field(default=0.0, ge=0, le=1)
    federation_round: int = Field(default=0, ge=0)
    federation_hash: str = Field(default="")


class SupplyChainCognitiveGraph(BaseModel):
    __version__: str = "1.0.0"
    graph_id: str = Field(default_factory=lambda: _make_id("CG"))
    nodes_count: int = Field(default=0, ge=0)
    edges_count: int = Field(default=0, ge=0)
    critical_paths: list[str] = Field(default_factory=list)
    bottleneck_nodes: list[str] = Field(default_factory=list)
    redundancy_score: float = Field(default=0.0, ge=0, le=1)
    resilience_index: float = Field(default=0.0, ge=0, le=1)
    graph_density: float = Field(default=0.0, ge=0, le=1)
    graph_hash: str = Field(default="")


class TradeRouteDisruptionModel(BaseModel):
    __version__: str = "1.0.0"
    model_id: str = Field(default_factory=lambda: _make_id("TR"))
    route_identifier: str = Field(default="")
    disruption_probability: float = Field(default=0.0, ge=0, le=1)
    alternative_routes: list[str] = Field(default_factory=list)
    transit_time_increase_pct: float = Field(default=0.0)
    cost_increase_pct: float = Field(default=0.0)
    chokepoint_vulnerability_score: float = Field(default=0.0, ge=0, le=1)
    geopolitical_stability_index: float = Field(default=0.0, ge=0, le=1)
    model_hash: str = Field(default="")


class ResourceScarcityProjection(BaseModel):
    __version__: str = "1.0.0"
    projection_id: str = Field(default_factory=lambda: _make_id("RS"))
    resource_type: str = Field(default="")
    current_availability_index: float = Field(default=0.0, ge=0, le=1)
    projected_scarcity_timeline_months: int = Field(default=0, ge=0)
    alternative_sources: list[str] = Field(default_factory=list)
    demand_growth_rate: float = Field(default=0.0)
    supply_elasticity: float = Field(default=0.0, ge=0, le=1)
    sustainability_score: float = Field(default=0.0, ge=0, le=1)
    projection_hash: str = Field(default="")


class PlanetarySupplyNetworkReport(BaseModel):
    __version__: str = "1.0.0"
    report_id: str = Field(default="")
    geopolitical_shock: Optional[GeopoliticalShockPropagation] = None
    regional_risk: Optional[RegionalRiskCorrelation] = None
    inventory_balance: Optional[GlobalInventoryDynamicBalance] = None
    federation: Optional[MultiContinentFederationOptimization] = None
    cognitive_graph: Optional[SupplyChainCognitiveGraph] = None
    trade_route: Optional[TradeRouteDisruptionModel] = None
    resource_scarcity: Optional[ResourceScarcityProjection] = None
    overall_planetary_supply_score: float = Field(default=0.0, ge=0, le=1)
    summary: str = Field(default="")
    generated_at: datetime = Field(default_factory=datetime.utcnow)
