from __future__ import annotations

import hashlib
from typing import Any, Optional

from .schemas import RegionalAnomalyCorrelation


class RegionalAnomalyCorrelator:
    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        src = data or {}
        region = str(src.get("region", ""))
        factories_in_region: list[str] = list(src.get("factories_in_region", []))
        anomaly_types: list[str] = list(src.get("anomaly_types", []))
        raw_strength = float(src.get("correlation_strength", 0.0))
        correlation_strength = max(0.0, min(1.0, raw_strength))

        # significance_level defaults to correlation_strength * 0.95
        significance_level = round(correlation_strength * 0.95, 4)
        if "significance_level" in src:
            significance_level = max(0.0, min(1.0, float(src["significance_level"])))

        hash_input = "|".join([
            region,
            ",".join(sorted(factories_in_region)),
            ",".join(sorted(anomaly_types)),
            str(round(correlation_strength, 4)),
            str(round(significance_level, 4)),
        ])
        correlation_hash = hashlib.sha256(hash_input.encode()).hexdigest()

        return {
            "region": region,
            "factories_in_region": factories_in_region,
            "anomaly_types": anomaly_types,
            "correlation_strength": round(correlation_strength, 4),
            "significance_level": round(significance_level, 4),
            "correlation_hash": correlation_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> RegionalAnomalyCorrelation:
        return RegionalAnomalyCorrelation(
            region=result.get("region", ""),
            factories_in_region=result.get("factories_in_region", []),
            anomaly_types=result.get("anomaly_types", []),
            correlation_strength=result.get("correlation_strength", 0.0),
            significance_level=result.get("significance_level", 0.0),
            correlation_hash=result.get("correlation_hash", ""),
        )
