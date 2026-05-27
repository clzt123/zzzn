from __future__ import annotations

import threading
from typing import Any, Optional

from economics.supply_chain.schemas import SupplyChainReport
from economics.supply_chain.risk_assessment import SupplyChainRiskAssessor
from economics.supply_chain.cost_optimizer import CostDynamicOptimizer
from economics.supply_chain.supplier_predictor import SupplierBehaviorPredictor
from economics.supply_chain.inventory_linkage import GlobalInventoryLinkageAnalyzer
from economics.supply_chain.shock_simulator import EconomicShockSimulator
from economics.supply_chain.procurement_strategy import ProcurementStrategyOptimizer
from economics.supply_chain.logistics_resilience import LogisticsResilienceAnalyzer


class SupplyChainCognitionEngine:
    """Singleton engine that composes all supply chain cognition components."""

    _instance: Optional[SupplyChainCognitionEngine] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        if not hasattr(self, "_initialized"):
            self._risk_assessor = SupplyChainRiskAssessor()
            self._cost_optimizer = CostDynamicOptimizer()
            self._supplier_predictor = SupplierBehaviorPredictor()
            self._inventory_linkage = GlobalInventoryLinkageAnalyzer()
            self._shock_simulator = EconomicShockSimulator()
            self._procurement_strategy = ProcurementStrategyOptimizer()
            self._logistics_resilience = LogisticsResilienceAnalyzer()
            self._initialized = True

    @classmethod
    def get_instance(cls) -> SupplyChainCognitionEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: Optional[dict[str, Any]] = None) -> SupplyChainReport:
        src = data or {}

        risk_data = src.get("risk", None)
        cost_data = src.get("cost", None)
        supplier_data = src.get("supplier", None)
        inventory_data = src.get("inventory", None)
        shock_data = src.get("shock", None)
        procurement_data = src.get("procurement", None)
        logistics_data = src.get("logistics", None)

        risk_result = self._risk_assessor.run(risk_data)
        cost_result = self._cost_optimizer.run(cost_data)
        supplier_result = self._supplier_predictor.run(supplier_data)
        inventory_result = self._inventory_linkage.run(inventory_data)
        shock_result = self._shock_simulator.run(shock_data)
        procurement_result = self._procurement_strategy.run(procurement_data)
        logistics_result = self._logistics_resilience.run(logistics_data)

        risk_schema = self._risk_assessor.to_schema(risk_result)
        cost_schema = self._cost_optimizer.to_schema(cost_result)
        supplier_schema = self._supplier_predictor.to_schema(supplier_result)
        inventory_schema = self._inventory_linkage.to_schema(inventory_result)
        shock_schema = self._shock_simulator.to_schema(shock_result)
        procurement_schema = self._procurement_strategy.to_schema(procurement_result)
        logistics_schema = self._logistics_resilience.to_schema(logistics_result)

        scores = [
            1.0 - risk_schema.risk_score,
            cost_schema.savings_percentage,
            supplier_schema.predicted_reliability,
            inventory_schema.inventory_sync_score,
            1.0 - shock_schema.shock_magnitude,
            procurement_schema.cost_efficiency,
            logistics_schema.resilience_score,
        ]
        overall_score = round(sum(scores) / len(scores), 4)

        summary = (
            f"Supply Chain Assessment: Overall Score={overall_score:.4f}. "
            f"Risk={risk_schema.risk_score:.4f}, "
            f"Savings={cost_schema.savings_percentage:.4f}, "
            f"Reliability={supplier_schema.predicted_reliability:.4f}, "
            f"Sync={inventory_schema.inventory_sync_score:.4f}, "
            f"Shock={shock_schema.shock_magnitude:.4f}, "
            f"Efficiency={procurement_schema.cost_efficiency:.4f}, "
            f"Resilience={logistics_schema.resilience_score:.4f}."
        )

        return SupplyChainReport(
            risk_assessment=risk_schema,
            cost_optimization=cost_schema,
            supplier_prediction=supplier_schema,
            inventory_linkage=inventory_schema,
            shock_simulation=shock_schema,
            procurement_strategy=procurement_schema,
            logistics_resilience=logistics_schema,
            overall_supply_chain_score=overall_score,
            summary=summary,
        )
