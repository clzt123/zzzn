from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from ecosystem.supraintelligence.schemas import (
    PREFIX,
    CivilizationCoordinationStability,
)


class CivilizationCoordinationStabilityAnalyzer:
    """Analyzes coordination stability across coordinated civilizations."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self.data = data or {}

    def process(self) -> dict[str, Any]:
        civilizations = self.data.get("coordinated_civilizations", 1)
        if not isinstance(civilizations, int) or civilizations < 1:
            civilizations = 1
        sync_accuracy = self.data.get("sync_accuracy_pct", 100.0)
        if not isinstance(sync_accuracy, (int, float)):
            sync_accuracy = 100.0
        latency = self.data.get("coordination_latency_ms", 0.0)
        if not isinstance(latency, (int, float)) or latency < 0:
            latency = 0.0
        stability_margin = self.data.get("stability_margin", 100.0)
        if not isinstance(stability_margin, (int, float)):
            stability_margin = 100.0

        sync_accuracy = max(0.0, min(100.0, sync_accuracy))
        latency_penalty = min(latency / 10.0, 50.0)
        civil_bonus = min(civilizations * 0.5, 10.0)
        margin = max(0.0, min(100.0, sync_accuracy - latency_penalty + civil_bonus))

        return {
            "coordination_id": self.data.get(
                "coordination_id",
                f"{PREFIX}-COORD-{uuid.uuid4().hex[:8]}",
            ),
            "coordinated_civilizations": civilizations,
            "sync_accuracy_pct": round(sync_accuracy, 4),
            "coordination_latency_ms": round(latency, 4),
            "stability_margin": round(margin, 4),
        }

    def to_schema(self, result: dict[str, Any]) -> CivilizationCoordinationStability:
        return CivilizationCoordinationStability(
            coordination_id=result["coordination_id"],
            coordinated_civilizations=result["coordinated_civilizations"],
            sync_accuracy_pct=result["sync_accuracy_pct"],
            coordination_latency_ms=result["coordination_latency_ms"],
            stability_margin=result["stability_margin"],
        )
