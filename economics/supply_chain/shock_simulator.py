from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any, Optional

from economics.supply_chain.schemas import PREFIX, EconomicShockSimulation


class EconomicShockSimulator:
    """Simulates economic shocks and estimates recovery times for impacted supply chain nodes."""

    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        src = data or {}
        shock_type = str(src.get("shock_type", "demand_shift"))
        shock_magnitude = float(src.get("shock_magnitude", 0.3))
        if shock_magnitude < 0.0:
            shock_magnitude = 0.0
        if shock_magnitude > 1.0:
            shock_magnitude = 1.0

        impacted_nodes = list(src.get("impacted_nodes", ["NODE-1"]))
        recovery_time_estimate = round(shock_magnitude * 100.0, 4)

        content = f"{shock_type}|{shock_magnitude}|{','.join(impacted_nodes)}|{recovery_time_estimate}"
        simulation_hash = hashlib.sha256(content.encode()).hexdigest()

        return {
            "simulation_id": f"{PREFIX}-ES-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}",
            "shock_type": shock_type,
            "shock_magnitude": shock_magnitude,
            "impacted_nodes": impacted_nodes,
            "recovery_time_estimate": recovery_time_estimate,
            "simulation_hash": simulation_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> EconomicShockSimulation:
        return EconomicShockSimulation(**result)
