from __future__ import annotations

from typing import Any

from constitutional.metagovernance.schemas import AmendmentSurvivabilityModel


DEFAULT_AMENDMENT_SCENARIOS: list[str] = [
    "minor_textual_patch",
    "structural_revision",
    "rights_expansion",
    "governance_overhaul",
    "complete_replacement",
]


class AmendmentSurvivabilityModelEngine:
    """Engine for modeling constitutional amendment survivability.

    Evaluates the probability that a constitution survives various amendment
    scenarios, computing survival probability, extinction risk, and a composite
    robustness index.
    """

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self.data = data if data is not None else {}

    def assess(self) -> dict[str, Any]:
        scenarios: list[str] = self.data.get(
            "scenarios", list(DEFAULT_AMENDMENT_SCENARIOS)
        )
        num_scenarios = len(scenarios)
        base_survival: float = self.data.get("base_survival", 0.85)
        amendments: int = self.data.get("amendments", 0)

        survival_probability = max(
            0.0, min(1.0, base_survival - (0.02 * amendments))
        )
        extinction_risk = 1.0 - survival_probability
        robustness_index = min(
            1.0,
            max(
                0.0,
                (survival_probability * num_scenarios)
                / max(num_scenarios + amendments, 1),
            ),
        )

        return {
            "amendment_scenarios": scenarios,
            "survival_probability": round(survival_probability, 4),
            "extinction_risk": round(extinction_risk, 4),
            "robustness_index": round(robustness_index, 4),
        }

    def to_schema(
        self, result: dict[str, Any]
    ) -> AmendmentSurvivabilityModel:
        return AmendmentSurvivabilityModel(**result)
