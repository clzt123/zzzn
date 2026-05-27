from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any, Optional

from planetary.supply_network.schemas import PREFIX, ResourceScarcityProjection


class ResourceScarcityProjectionEngine:
    """Projects resource scarcity timelines across planetary supply networks."""

    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        src = data or {}
        resource_type = str(src.get("resource_type", ""))
        current_availability_index = float(src.get("current_availability_index", 0.0))
        projected_scarcity_timeline_months = int(
            src.get("projected_scarcity_timeline_months", 0)
        )
        alternative_sources = list(src.get("alternative_sources", []))
        demand_growth_rate = float(src.get("demand_growth_rate", 0.0))
        supply_elasticity = float(src.get("supply_elasticity", 0.0))
        sustainability_score = float(src.get("sustainability_score", 0.0))

        # Clamp scores to [0,1]
        if current_availability_index < 0.0:
            current_availability_index = 0.0
        if current_availability_index > 1.0:
            current_availability_index = 1.0
        if supply_elasticity < 0.0:
            supply_elasticity = 0.0
        if supply_elasticity > 1.0:
            supply_elasticity = 1.0
        if sustainability_score < 0.0:
            sustainability_score = 0.0
        if sustainability_score > 1.0:
            sustainability_score = 1.0
        if projected_scarcity_timeline_months < 0:
            projected_scarcity_timeline_months = 0

        # Deterministic SHA-256 hash from data content only
        content = (
            f"{resource_type}|"
            f"{current_availability_index}|"
            f"{projected_scarcity_timeline_months}|"
            f"{','.join(sorted(alternative_sources))}|"
            f"{demand_growth_rate}|"
            f"{supply_elasticity}|"
            f"{sustainability_score}"
        )
        projection_hash = hashlib.sha256(content.encode()).hexdigest()

        projection_id = (
            f"{PREFIX}-RS-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-"
            f"{uuid.uuid4().hex[:8]}"
        )

        return {
            "projection_id": projection_id,
            "resource_type": resource_type,
            "current_availability_index": current_availability_index,
            "projected_scarcity_timeline_months": projected_scarcity_timeline_months,
            "alternative_sources": alternative_sources,
            "demand_growth_rate": demand_growth_rate,
            "supply_elasticity": supply_elasticity,
            "sustainability_score": sustainability_score,
            "projection_hash": projection_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> ResourceScarcityProjection:
        return ResourceScarcityProjection(**result)
