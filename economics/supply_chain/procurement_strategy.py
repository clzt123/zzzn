from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any, Optional

from economics.supply_chain.schemas import PREFIX, ProcurementStrategy


class ProcurementStrategyOptimizer:
    """Optimizes procurement strategies for cost efficiency, supplier diversification, and lead time reduction."""

    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        src = data or {}
        strategy_name = str(src.get("strategy_name", "balanced"))
        cost_efficiency = float(src.get("cost_efficiency", 0.7))
        if cost_efficiency < 0.0:
            cost_efficiency = 0.0
        if cost_efficiency > 1.0:
            cost_efficiency = 1.0

        supplier_diversification = float(src.get("supplier_diversification", 0.6))
        if supplier_diversification < 0.0:
            supplier_diversification = 0.0
        if supplier_diversification > 1.0:
            supplier_diversification = 1.0

        lead_time_reduction = float(src.get("lead_time_reduction", 0.5))
        if lead_time_reduction < 0.0:
            lead_time_reduction = 0.0
        if lead_time_reduction > 1.0:
            lead_time_reduction = 1.0

        content = f"{strategy_name}|{cost_efficiency}|{supplier_diversification}|{lead_time_reduction}"
        strategy_hash = hashlib.sha256(content.encode()).hexdigest()

        return {
            "strategy_id": f"{PREFIX}-PS-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}",
            "strategy_name": strategy_name,
            "cost_efficiency": cost_efficiency,
            "supplier_diversification": supplier_diversification,
            "lead_time_reduction": lead_time_reduction,
            "strategy_hash": strategy_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> ProcurementStrategy:
        return ProcurementStrategy(**result)
