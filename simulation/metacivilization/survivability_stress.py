from __future__ import annotations

import uuid
from typing import Any

from simulation.metacivilization.schemas import PREFIX, SovereigntySurvivabilityStressTest


class SovereigntySurvivabilityStressTester:
    """Tests civilization survivability under extreme stress scenarios."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self.data: dict[str, Any] = data or {}

    def run(self) -> dict[str, Any]:
        scenarios: list[str] = self.data.get(
            "scenarios",
            [
                "resource_exhaustion",
                "existential_threat",
                "internal_collapse",
                "external_invasion",
                "ecological_catastrophe",
                "technological_singularity_crisis",
            ],
        )

        breaking_point: bool = self.data.get("breaking_point", False)
        recovery: float = self.data.get("recovery", 0.72)
        resilience_index: float = self.data.get(
            "resilience_index",
            0.0 if breaking_point else recovery * 0.85,
        )

        return {
            "stress_id": f"{PREFIX}-SSS-{uuid.uuid4().hex[:8]}",
            "stress_scenarios": scenarios,
            "breaking_point_detected": breaking_point,
            "recovery_potential": recovery,
            "stress_resilience_index": round(resilience_index, 4),
        }

    def to_schema(
        self, result: dict[str, Any]
    ) -> SovereigntySurvivabilityStressTest:
        return SovereigntySurvivabilityStressTest(
            stress_id=result["stress_id"],
            stress_scenarios=result["stress_scenarios"],
            breaking_point_detected=result["breaking_point_detected"],
            recovery_potential=result["recovery_potential"],
            stress_resilience_index=result["stress_resilience_index"],
        )
