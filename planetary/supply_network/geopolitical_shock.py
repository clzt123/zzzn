from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any, Optional

from planetary.supply_network.schemas import PREFIX, GeopoliticalShockPropagation


class GeopoliticalShockPropagationModeler:
    """Models geopolitical shock propagation across supply networks."""

    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        src = data or {}
        source_region = str(src.get("source_region", ""))
        affected_regions = list(src.get("affected_regions", []))
        propagation_speed = float(src.get("propagation_speed", 0.0))
        disruption_magnitude = float(src.get("disruption_magnitude", 0.0))
        cascading_depth = int(src.get("cascading_depth", 0))
        trade_route_impact_pct = float(src.get("trade_route_impact_pct", 0.0))
        recovery_timeline_days = int(src.get("recovery_timeline_days", 0))
        confidence_interval_lower = float(src.get("confidence_interval_lower", 0.0))
        confidence_interval_upper = float(src.get("confidence_interval_upper", 0.0))

        # Clamp scores to [0,1]
        if propagation_speed < 0.0:
            propagation_speed = 0.0
        if propagation_speed > 1.0:
            propagation_speed = 1.0
        if disruption_magnitude < 0.0:
            disruption_magnitude = 0.0
        if disruption_magnitude > 1.0:
            disruption_magnitude = 1.0
        if trade_route_impact_pct < 0.0:
            trade_route_impact_pct = 0.0
        if trade_route_impact_pct > 1.0:
            trade_route_impact_pct = 1.0
        if cascading_depth < 0:
            cascading_depth = 0
        if recovery_timeline_days < 0:
            recovery_timeline_days = 0

        # Deterministic SHA-256 hash from data content only
        content = (
            f"{source_region}|"
            f"{','.join(sorted(affected_regions))}|"
            f"{propagation_speed}|"
            f"{disruption_magnitude}|"
            f"{cascading_depth}|"
            f"{trade_route_impact_pct}|"
            f"{recovery_timeline_days}|"
            f"{confidence_interval_lower}|"
            f"{confidence_interval_upper}"
        )
        shock_hash = hashlib.sha256(content.encode()).hexdigest()

        shock_propagation_id = (
            f"{PREFIX}-GS-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-"
            f"{uuid.uuid4().hex[:8]}"
        )

        return {
            "shock_propagation_id": shock_propagation_id,
            "source_region": source_region,
            "affected_regions": affected_regions,
            "propagation_speed": propagation_speed,
            "disruption_magnitude": disruption_magnitude,
            "cascading_depth": cascading_depth,
            "trade_route_impact_pct": trade_route_impact_pct,
            "recovery_timeline_days": recovery_timeline_days,
            "confidence_interval_lower": confidence_interval_lower,
            "confidence_interval_upper": confidence_interval_upper,
            "shock_hash": shock_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> GeopoliticalShockPropagation:
        return GeopoliticalShockPropagation(**result)
