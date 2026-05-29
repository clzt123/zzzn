from __future__ import annotations

import json
from typing import Any

from operations.simulation.pilot.factory_integration.schemas import HallucinationRate


class HallucinationRateMonitor:
    """Monitors AI hallucination rates."""

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        if data is None:
            data = {}
        h_count = int(data.get("hallucination_count", data.get("hallucinations", 5)))
        total = int(data.get("total_recommendations", data.get("total", 100)))
        h_types = list(data.get("hallucination_types", data.get("types", [])))
        severity = str(data.get("severity_distribution", data.get("severity", "")))
        if total > 0:
            rate = round(h_count / total, 4)
        else:
            rate = 0.0
        rate = max(0.0, min(1.0, rate))
        return {
            "hallucination_count": max(0, h_count),
            "total_recommendations": max(0, total),
            "hallucination_rate": rate,
            "hallucination_types": h_types,
            "severity_distribution": severity,
        }

    def to_schema(self, result: dict[str, Any] | None = None) -> HallucinationRate:
        if result is None:
            result = {}
        return HallucinationRate(
            hallucination_count=int(result.get("hallucination_count", 0)),
            total_recommendations=int(result.get("total_recommendations", 0)),
            hallucination_rate=round(float(result.get("hallucination_rate", 0.0)), 4),
            hallucination_types=list(result.get("hallucination_types", [])),
            severity_distribution=str(result.get("severity_distribution", "")),
        )
