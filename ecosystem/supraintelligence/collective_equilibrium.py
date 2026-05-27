from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from ecosystem.supraintelligence.schemas import (
    PREFIX,
    CollectiveCognitionEquilibrium,
)


class CollectiveCognitionEquilibriumAnalyzer:
    """Analyzes collective cognition equilibrium across participating intelligences."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self.data = data or {}

    def process(self) -> dict[str, Any]:
        participants = self.data.get("participating_intelligences", 1)
        if not isinstance(participants, int) or participants < 1:
            participants = 1
        load_dist = self.data.get("cognition_load_distribution", 0.5)
        if not isinstance(load_dist, (int, float)):
            load_dist = 0.5
        conflicts = self.data.get("cognitive_conflict_count", 0)
        if not isinstance(conflicts, int) or conflicts < 0:
            conflicts = 0

        ideal_load = 1.0 / max(participants, 1)
        load_deviation = abs(load_dist - ideal_load)
        stability = max(0.0, min(100.0, 100.0 * (1.0 - load_deviation)))
        stability = max(0.0, stability - conflicts * 2.0)

        return {
            "equilibrium_id": self.data.get(
                "equilibrium_id",
                f"{PREFIX}-EQ-{uuid.uuid4().hex[:8]}",
            ),
            "participating_intelligences": participants,
            "cognition_load_distribution": round(load_dist, 4),
            "equilibrium_stability": round(min(100.0, max(0.0, stability)), 4),
            "cognitive_conflict_count": conflicts,
        }

    def to_schema(self, result: dict[str, Any]) -> CollectiveCognitionEquilibrium:
        return CollectiveCognitionEquilibrium(
            equilibrium_id=result["equilibrium_id"],
            participating_intelligences=result["participating_intelligences"],
            cognition_load_distribution=result["cognition_load_distribution"],
            equilibrium_stability=result["equilibrium_stability"],
            cognitive_conflict_count=result["cognitive_conflict_count"],
        )
