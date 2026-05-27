"""cognitive/fabric/supply_chain_fabric — supply chain intelligence fabric"""

from __future__ import annotations

import uuid

from cognitive.fabric.schemas import SupplyChainIntelligence


class SupplyChainIntelligenceFabric:
    """Analyzes supply chain data for cross-domain intelligence."""

    def analyze(self, data: dict | None = None) -> dict:
        data = data or {}

        on_time = data.get("on_time_delivery_pct", 100.0)
        vendor_risk = data.get("vendor_risk_score", 0.0)
        inventory_health = data.get("inventory_health_pct", 100.0)

        disruption_prob = max(0.0, min(100.0, (100 - on_time) * 0.4 + vendor_risk * 0.4 + (100 - inventory_health) * 0.2))

        return {
            "active_suppliers": data.get("active_suppliers", 0),
            "on_time_delivery_pct": on_time,
            "vendor_risk_score": vendor_risk,
            "inventory_health_pct": inventory_health,
            "disruption_probability_pct": round(disruption_prob, 2),
        }

    def to_schema(self, result: dict) -> SupplyChainIntelligence:
        return SupplyChainIntelligence(
            intelligence_id=f"CF-SC-{uuid.uuid4().hex[:8]}",
            active_suppliers=result["active_suppliers"],
            on_time_delivery_pct=result["on_time_delivery_pct"],
            vendor_risk_score=result["vendor_risk_score"],
            inventory_health_pct=result["inventory_health_pct"],
            disruption_probability_pct=result["disruption_probability_pct"],
        )
