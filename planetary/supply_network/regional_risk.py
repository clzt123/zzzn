from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any, Optional

from planetary.supply_network.schemas import PREFIX, RegionalRiskCorrelation


class RegionalRiskCorrelationEngine:
    """Correlates regional risks across planetary supply networks."""

    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        src = data or {}
        region_a = str(src.get("region_a", ""))
        region_b = str(src.get("region_b", ""))
        correlation_coefficient = float(src.get("correlation_coefficient", 0.0))
        shared_supply_nodes = list(src.get("shared_supply_nodes", []))
        risk_transmission_lag_days = int(src.get("risk_transmission_lag_days", 0))
        statistical_significance_p_value = float(
            src.get("statistical_significance_p_value", 0.0)
        )
        correlation_confidence = float(src.get("correlation_confidence", 0.0))

        # Clamp scores to [0,1] and correlation to [-1,1]
        if correlation_coefficient < -1.0:
            correlation_coefficient = -1.0
        if correlation_coefficient > 1.0:
            correlation_coefficient = 1.0
        if correlation_confidence < 0.0:
            correlation_confidence = 0.0
        if correlation_confidence > 1.0:
            correlation_confidence = 1.0
        if risk_transmission_lag_days < 0:
            risk_transmission_lag_days = 0

        # Deterministic SHA-256 hash from data content only
        content = (
            f"{region_a}|"
            f"{region_b}|"
            f"{correlation_coefficient}|"
            f"{','.join(sorted(shared_supply_nodes))}|"
            f"{risk_transmission_lag_days}|"
            f"{statistical_significance_p_value}|"
            f"{correlation_confidence}"
        )
        correlation_hash = hashlib.sha256(content.encode()).hexdigest()

        correlation_id = (
            f"{PREFIX}-RR-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-"
            f"{uuid.uuid4().hex[:8]}"
        )

        return {
            "correlation_id": correlation_id,
            "region_a": region_a,
            "region_b": region_b,
            "correlation_coefficient": correlation_coefficient,
            "shared_supply_nodes": shared_supply_nodes,
            "risk_transmission_lag_days": risk_transmission_lag_days,
            "statistical_significance_p_value": statistical_significance_p_value,
            "correlation_confidence": correlation_confidence,
            "correlation_hash": correlation_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> RegionalRiskCorrelation:
        return RegionalRiskCorrelation(**result)
