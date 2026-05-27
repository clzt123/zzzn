from __future__ import annotations

import uuid
from typing import Any

from simulation.metacivilization.schemas import PREFIX, TranscendenceResilienceScore


class TranscendenceResilienceScorer:
    """Scores a civilization's overall transcendence resilience."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self.data: dict[str, Any] = data or {}

    def run(self) -> dict[str, Any]:
        capacity: float = self.data.get("capacity", 0.78)
        velocity: float = self.data.get("velocity", 0.65)
        readiness: float = self.data.get("readiness", 0.72)

        overall: float = min(
            1.0,
            (capacity * 0.4 + velocity * 0.3 + readiness * 0.3),
        )

        return {
            "resilience_id": f"{PREFIX}-TRS-{uuid.uuid4().hex[:8]}",
            "transcendence_capacity": capacity,
            "adaptation_velocity": velocity,
            "recovery_readiness": readiness,
            "overall_transcendence_resilience": round(overall, 4),
        }

    def to_schema(
        self, result: dict[str, Any]
    ) -> TranscendenceResilienceScore:
        return TranscendenceResilienceScore(
            resilience_id=result["resilience_id"],
            transcendence_capacity=result["transcendence_capacity"],
            adaptation_velocity=result["adaptation_velocity"],
            recovery_readiness=result["recovery_readiness"],
            overall_transcendence_resilience=result[
                "overall_transcendence_resilience"
            ],
        )
