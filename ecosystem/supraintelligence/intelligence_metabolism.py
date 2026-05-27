from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from ecosystem.supraintelligence.schemas import (
    PREFIX,
    DistributedIntelligenceMetabolism,
)


class DistributedIntelligenceMetabolismMonitor:
    """Monitors distributed intelligence metabolism across the ecosystem."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self.data = data or {}

    def process(self) -> dict[str, Any]:
        throughput = self.data.get("intelligence_throughput", 100.0)
        if not isinstance(throughput, (int, float)) or throughput < 0:
            throughput = 0.0
        efficiency = self.data.get("energy_efficiency", 100.0)
        if not isinstance(efficiency, (int, float)):
            efficiency = 100.0
        waste_heat = self.data.get("waste_heat_ratio", 0.1)
        if not isinstance(waste_heat, (int, float)):
            waste_heat = 0.0

        efficiency = max(0.0, min(100.0, efficiency))
        waste_heat = max(0.0, min(1.0, waste_heat))
        health = efficiency * (1.0 - waste_heat)

        return {
            "metabolism_id": self.data.get(
                "metabolism_id",
                f"{PREFIX}-MET-{uuid.uuid4().hex[:8]}",
            ),
            "intelligence_throughput": round(float(throughput), 4),
            "energy_efficiency": round(efficiency, 4),
            "waste_heat_ratio": round(waste_heat, 4),
            "metabolic_health": round(min(100.0, max(0.0, health)), 4),
        }

    def to_schema(self, result: dict[str, Any]) -> DistributedIntelligenceMetabolism:
        return DistributedIntelligenceMetabolism(
            metabolism_id=result["metabolism_id"],
            intelligence_throughput=result["intelligence_throughput"],
            energy_efficiency=result["energy_efficiency"],
            waste_heat_ratio=result["waste_heat_ratio"],
            metabolic_health=result["metabolic_health"],
        )
