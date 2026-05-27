"""risk/transcendent/existential_scoring — existential continuity scoring"""

from __future__ import annotations

import hashlib
import uuid
from typing import Any

from risk.transcendent.schemas import ExistentialContinuityScore

PREFIX = "RTX"


class ExistentialContinuityScorer:
    """Scores existential continuity across civilization epochs."""

    def score(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}

        resilience = float(data.get("resilience_capacity", 50.0))
        adaptation = float(data.get("adaptation_potential", 50.0))
        governance = float(data.get("governance_endurance", 50.0))
        stress_input = data.get("stress_factors", [])

        resilience_capacity = round(min(100.0, max(0.0, resilience)), 2)
        adaptation_potential = round(min(100.0, max(0.0, adaptation)), 2)
        governance_endurance = round(min(100.0, max(0.0, governance)), 2)

        # Overall existential score: weighted average
        raw_score = (
            resilience_capacity * 0.40
            + adaptation_potential * 0.35
            + governance_endurance * 0.25
        )

        # Stress factors reduce overall score
        stress_factors: list[str] = []
        if isinstance(stress_input, list):
            stress_factors = [str(s) for s in stress_input if s]

        stress_penalty = 0.0
        for stress in stress_factors:
            h = hashlib.sha256(stress.encode()).hexdigest()
            penalty = (int(h[:4], 16) % 300) / 100.0  # 0.0 to 3.0
            stress_penalty += penalty

        overall_existential_score = round(min(100.0, max(0.0, raw_score - stress_penalty)), 2)

        return {
            "resilience_capacity": resilience_capacity,
            "adaptation_potential": adaptation_potential,
            "governance_endurance": governance_endurance,
            "overall_existential_score": overall_existential_score,
        }

    def to_schema(self, result: dict[str, Any]) -> ExistentialContinuityScore:
        return ExistentialContinuityScore(
            continuity_id=f"{PREFIX}-CNT-{uuid.uuid4().hex[:8]}",
            resilience_capacity=result["resilience_capacity"],
            adaptation_potential=result["adaptation_potential"],
            governance_endurance=result["governance_endurance"],
            overall_existential_score=result["overall_existential_score"],
        )
