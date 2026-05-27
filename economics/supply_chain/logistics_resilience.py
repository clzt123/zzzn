from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any, Optional

from economics.supply_chain.schemas import PREFIX, LogisticsResilienceMetric


class LogisticsResilienceAnalyzer:
    """Analyzes logistics resilience including transport mode resilience and disruption recovery."""

    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        src = data or {}
        transport_mode = str(src.get("transport_mode", "road"))
        resilience_score = float(src.get("resilience_score", 0.65))
        if resilience_score < 0.0:
            resilience_score = 0.0
        if resilience_score > 1.0:
            resilience_score = 1.0

        disruption_recovery_hours = float(src.get("disruption_recovery_hours", 24.0))
        if disruption_recovery_hours < 0.0:
            disruption_recovery_hours = 0.0

        alternative_routes = int(src.get("alternative_routes", 3))
        if alternative_routes < 0:
            alternative_routes = 0

        content = f"{transport_mode}|{resilience_score}|{disruption_recovery_hours}|{alternative_routes}"
        logistics_hash = hashlib.sha256(content.encode()).hexdigest()

        return {
            "metric_id": f"{PREFIX}-LR-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}",
            "transport_mode": transport_mode,
            "resilience_score": resilience_score,
            "disruption_recovery_hours": disruption_recovery_hours,
            "alternative_routes": alternative_routes,
            "logistics_hash": logistics_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> LogisticsResilienceMetric:
        return LogisticsResilienceMetric(**result)
