from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any, Optional

from planetary.supply_network.schemas import PREFIX, GlobalInventoryDynamicBalance


class GlobalInventoryDynamicBalanceOptimizer:
    """Optimizes global inventory balance across planetary supply networks."""

    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        src = data or {}
        inventory_nodes = list(src.get("inventory_nodes", []))
        current_balance_score = float(src.get("current_balance_score", 0.0))
        optimal_reallocation_plan = list(src.get("optimal_reallocation_plan", []))
        stockout_risk_pct = float(src.get("stockout_risk_pct", 0.0))
        surplus_regions = list(src.get("surplus_regions", []))
        deficit_regions = list(src.get("deficit_regions", []))
        rebalancing_cost_estimate = float(src.get("rebalancing_cost_estimate", 0.0))

        # Clamp scores to [0,1]
        if current_balance_score < 0.0:
            current_balance_score = 0.0
        if current_balance_score > 1.0:
            current_balance_score = 1.0
        if stockout_risk_pct < 0.0:
            stockout_risk_pct = 0.0
        if stockout_risk_pct > 1.0:
            stockout_risk_pct = 1.0
        if rebalancing_cost_estimate < 0.0:
            rebalancing_cost_estimate = 0.0

        # Deterministic SHA-256 hash from data content only
        content = (
            f"{','.join(sorted(inventory_nodes))}|"
            f"{current_balance_score}|"
            f"{','.join(optimal_reallocation_plan)}|"
            f"{stockout_risk_pct}|"
            f"{','.join(sorted(surplus_regions))}|"
            f"{','.join(sorted(deficit_regions))}|"
            f"{rebalancing_cost_estimate}"
        )
        balance_hash = hashlib.sha256(content.encode()).hexdigest()

        balance_id = (
            f"{PREFIX}-GI-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-"
            f"{uuid.uuid4().hex[:8]}"
        )

        return {
            "balance_id": balance_id,
            "inventory_nodes": inventory_nodes,
            "current_balance_score": current_balance_score,
            "optimal_reallocation_plan": optimal_reallocation_plan,
            "stockout_risk_pct": stockout_risk_pct,
            "surplus_regions": surplus_regions,
            "deficit_regions": deficit_regions,
            "rebalancing_cost_estimate": rebalancing_cost_estimate,
            "balance_hash": balance_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> GlobalInventoryDynamicBalance:
        return GlobalInventoryDynamicBalance(**result)
