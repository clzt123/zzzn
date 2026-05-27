from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any, Optional

from planetary.supply_network.schemas import PREFIX, TradeRouteDisruptionModel


class TradeRouteDisruptionModeler:
    """Models trade route disruption scenarios for planetary supply chains."""

    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        src = data or {}
        route_identifier = str(src.get("route_identifier", ""))
        disruption_probability = float(src.get("disruption_probability", 0.0))
        alternative_routes = list(src.get("alternative_routes", []))
        transit_time_increase_pct = float(src.get("transit_time_increase_pct", 0.0))
        cost_increase_pct = float(src.get("cost_increase_pct", 0.0))
        chokepoint_vulnerability_score = float(
            src.get("chokepoint_vulnerability_score", 0.0)
        )
        geopolitical_stability_index = float(
            src.get("geopolitical_stability_index", 0.0)
        )

        # Clamp scores to [0,1]
        if disruption_probability < 0.0:
            disruption_probability = 0.0
        if disruption_probability > 1.0:
            disruption_probability = 1.0
        if chokepoint_vulnerability_score < 0.0:
            chokepoint_vulnerability_score = 0.0
        if chokepoint_vulnerability_score > 1.0:
            chokepoint_vulnerability_score = 1.0
        if geopolitical_stability_index < 0.0:
            geopolitical_stability_index = 0.0
        if geopolitical_stability_index > 1.0:
            geopolitical_stability_index = 1.0

        # Deterministic SHA-256 hash from data content only
        content = (
            f"{route_identifier}|"
            f"{disruption_probability}|"
            f"{','.join(sorted(alternative_routes))}|"
            f"{transit_time_increase_pct}|"
            f"{cost_increase_pct}|"
            f"{chokepoint_vulnerability_score}|"
            f"{geopolitical_stability_index}"
        )
        model_hash = hashlib.sha256(content.encode()).hexdigest()

        model_id = (
            f"{PREFIX}-TR-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-"
            f"{uuid.uuid4().hex[:8]}"
        )

        return {
            "model_id": model_id,
            "route_identifier": route_identifier,
            "disruption_probability": disruption_probability,
            "alternative_routes": alternative_routes,
            "transit_time_increase_pct": transit_time_increase_pct,
            "cost_increase_pct": cost_increase_pct,
            "chokepoint_vulnerability_score": chokepoint_vulnerability_score,
            "geopolitical_stability_index": geopolitical_stability_index,
            "model_hash": model_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> TradeRouteDisruptionModel:
        return TradeRouteDisruptionModel(**result)
