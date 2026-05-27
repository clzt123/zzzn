"""risk/existential/extinction_forecaster — probabilistic civilization extinction modeling"""

from __future__ import annotations

import hashlib
import uuid
from typing import Any

from risk.existential.schemas import CivilizationExtinctionForecast

PREFIX = "REX"


class CivilizationExtinctionForecaster:
    """Probabilistic extinction modeling with scenario analysis over configurable time horizons."""

    def forecast(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}

        scenarios = data.get("scenarios", [])
        base_probability = float(data.get("base_probability", 0.0))
        horizon_years = float(data.get("time_horizon_years", 100.0))
        mitigation_factor = float(data.get("mitigation_factor", 1.0))

        # Process extinction scenarios
        extinction_scenarios: list[str] = []
        if isinstance(scenarios, list):
            extinction_scenarios = [str(s) for s in scenarios if s]

        # Each scenario contributes exponentially decaying risk
        scenario_boost = 0.0
        for i, _scenario in enumerate(extinction_scenarios):
            decay = 1.0 / (1.0 + float(i) * 0.5)
            scenario_boost += 10.0 * decay

        # Extinction probability: base + scenario contributions, mitigated
        raw_probability = base_probability + scenario_boost
        extinction_probability = min(100.0, round(raw_probability / max(0.1, mitigation_factor), 2))

        # Survival probability is the complement
        survival_probability = round(max(0.0, 100.0 - extinction_probability), 2)

        # Hash scenarios for tracking
        scenario_hash_input = "|".join(sorted(extinction_scenarios))
        _ = hashlib.sha256(scenario_hash_input.encode()).hexdigest()

        return {
            "extinction_scenarios": extinction_scenarios,
            "extinction_probability": extinction_probability,
            "time_horizon_years": horizon_years,
            "survival_probability": survival_probability,
        }

    def to_schema(self, result: dict[str, Any]) -> CivilizationExtinctionForecast:
        return CivilizationExtinctionForecast(
            extinction_id=f"{PREFIX}-EXT-{uuid.uuid4().hex[:8]}",
            extinction_scenarios=result["extinction_scenarios"],
            extinction_probability=result["extinction_probability"],
            time_horizon_years=result["time_horizon_years"],
            survival_probability=result["survival_probability"],
        )
