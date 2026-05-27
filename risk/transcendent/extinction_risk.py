"""risk/transcendent/extinction_risk — constitutional extinction risk analysis"""

from __future__ import annotations

import hashlib
import uuid
from typing import Any

from risk.transcendent.schemas import ConstitutionalExtinctionRisk

PREFIX = "RTX"


class ConstitutionalExtinctionRiskAnalyzer:
    """Analyzes constitutional-level extinction risk vectors."""

    def analyze(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}

        scenarios_input = data.get("scenarios", [])
        base_probability = float(data.get("base_probability", 0.0))
        mitigation_input = data.get("mitigation_factor")

        extinction_scenarios: list[str] = []
        if isinstance(scenarios_input, list):
            extinction_scenarios = [str(s) for s in scenarios_input if s]

        # Extinction probability via SHA-256 scenario hashing
        scenario_weights: list[float] = []
        for scenario in extinction_scenarios:
            h = hashlib.sha256(scenario.encode()).hexdigest()
            weight = (int(h[:8], 16) % 800) / 100.0  # 0.0 to 8.0
            scenario_weights.append(weight)

        scenario_contribution = sum(scenario_weights) if scenario_weights else 0.0
        extinction_probability = round(min(100.0, max(0.0, base_probability + scenario_contribution)), 2)

        # Survival horizon: decreases as extinction probability increases
        survival_horizon_years = round(max(10.0, 500.0 * (1.0 - extinction_probability / 100.0)), 1)

        # Mitigation effectiveness
        if mitigation_input is not None:
            mitigation_effectiveness = round(min(100.0, max(0.0, float(mitigation_input))), 2)
        else:
            mitigation_effectiveness = round(min(100.0, max(0.0, 100.0 - extinction_probability + len(extinction_scenarios) * 2.0)), 2)

        return {
            "extinction_scenarios": extinction_scenarios,
            "extinction_probability": extinction_probability,
            "survival_horizon_years": survival_horizon_years,
            "mitigation_effectiveness": mitigation_effectiveness,
        }

    def to_schema(self, result: dict[str, Any]) -> ConstitutionalExtinctionRisk:
        return ConstitutionalExtinctionRisk(
            extinction_id=f"{PREFIX}-EXT-{uuid.uuid4().hex[:8]}",
            extinction_scenarios=result["extinction_scenarios"],
            extinction_probability=result["extinction_probability"],
            survival_horizon_years=result["survival_horizon_years"],
            mitigation_effectiveness=result["mitigation_effectiveness"],
        )
