from __future__ import annotations

import threading
import uuid
from datetime import datetime
from typing import Any, Optional

from planetary.supply_network.schemas import PREFIX, PlanetarySupplyNetworkReport
from planetary.supply_network.geopolitical_shock import GeopoliticalShockPropagationModeler
from planetary.supply_network.regional_risk import RegionalRiskCorrelationEngine
from planetary.supply_network.inventory_balance import GlobalInventoryDynamicBalanceOptimizer
from planetary.supply_network.federation_optimizer import MultiContinentFederationOptimizer
from planetary.supply_network.cognitive_graph import SupplyChainCognitiveGraphBuilder
from planetary.supply_network.trade_route import TradeRouteDisruptionModeler
from planetary.supply_network.resource_scarcity import ResourceScarcityProjectionEngine


class PlanetarySupplyNetworkEngine:
    """Singleton engine that composes all planetary supply network components."""

    _instance: Optional[PlanetarySupplyNetworkEngine] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        if not hasattr(self, "_initialized"):
            self._geopolitical_shock = GeopoliticalShockPropagationModeler()
            self._regional_risk = RegionalRiskCorrelationEngine()
            self._inventory_balance = GlobalInventoryDynamicBalanceOptimizer()
            self._federation = MultiContinentFederationOptimizer()
            self._cognitive_graph = SupplyChainCognitiveGraphBuilder()
            self._trade_route = TradeRouteDisruptionModeler()
            self._resource_scarcity = ResourceScarcityProjectionEngine()
            self._initialized = True

    @classmethod
    def get_instance(cls) -> PlanetarySupplyNetworkEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(
        self, data: Optional[dict[str, Any]] = None
    ) -> PlanetarySupplyNetworkReport:
        src = data or {}

        geopolitical_data = src.get("geopolitical_shock", None)
        regional_risk_data = src.get("regional_risk", None)
        inventory_balance_data = src.get("inventory_balance", None)
        federation_data = src.get("federation", None)
        cognitive_graph_data = src.get("cognitive_graph", None)
        trade_route_data = src.get("trade_route", None)
        resource_scarcity_data = src.get("resource_scarcity", None)

        geopolitical_result = self._geopolitical_shock.run(geopolitical_data)
        regional_risk_result = self._regional_risk.run(regional_risk_data)
        inventory_balance_result = self._inventory_balance.run(inventory_balance_data)
        federation_result = self._federation.run(federation_data)
        cognitive_graph_result = self._cognitive_graph.run(cognitive_graph_data)
        trade_route_result = self._trade_route.run(trade_route_data)
        resource_scarcity_result = self._resource_scarcity.run(resource_scarcity_data)

        geopolitical_schema = self._geopolitical_shock.to_schema(geopolitical_result)
        regional_risk_schema = self._regional_risk.to_schema(regional_risk_result)
        inventory_balance_schema = self._inventory_balance.to_schema(
            inventory_balance_result
        )
        federation_schema = self._federation.to_schema(federation_result)
        cognitive_graph_schema = self._cognitive_graph.to_schema(
            cognitive_graph_result
        )
        trade_route_schema = self._trade_route.to_schema(trade_route_result)
        resource_scarcity_schema = self._resource_scarcity.to_schema(
            resource_scarcity_result
        )

        # Compute overall score as mean of 7 component scores
        scores = [
            1.0 - geopolitical_schema.disruption_magnitude,
            regional_risk_schema.correlation_confidence,
            inventory_balance_schema.current_balance_score,
            federation_schema.optimized_efficiency,
            cognitive_graph_schema.resilience_index,
            1.0 - trade_route_schema.disruption_probability,
            resource_scarcity_schema.current_availability_index,
        ]
        overall_score = round(sum(scores) / len(scores), 4)

        report_id = (
            f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-"
            f"{uuid.uuid4().hex[:8]}"
        )

        summary = (
            f"Planetary Supply Network Assessment: Overall Score={overall_score:.4f}. "
            f"Geopolitical Shock (disruption)={geopolitical_schema.disruption_magnitude:.4f}, "
            f"Regional Risk (confidence)={regional_risk_schema.correlation_confidence:.4f}, "
            f"Inventory Balance={inventory_balance_schema.current_balance_score:.4f}, "
            f"Federation Efficiency={federation_schema.optimized_efficiency:.4f}, "
            f"Resilience Index={cognitive_graph_schema.resilience_index:.4f}, "
            f"Trade Route Disruption={trade_route_schema.disruption_probability:.4f}, "
            f"Resource Availability={resource_scarcity_schema.current_availability_index:.4f}."
        )

        return PlanetarySupplyNetworkReport(
            report_id=report_id,
            geopolitical_shock=geopolitical_schema,
            regional_risk=regional_risk_schema,
            inventory_balance=inventory_balance_schema,
            federation=federation_schema,
            cognitive_graph=cognitive_graph_schema,
            trade_route=trade_route_schema,
            resource_scarcity=resource_scarcity_schema,
            overall_planetary_supply_score=overall_score,
            summary=summary,
        )
