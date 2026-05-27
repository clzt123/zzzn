"""risk/transcendent/survivability_forecaster — civilization survivability forecasting"""

from __future__ import annotations

import hashlib
import uuid
from typing import Any

from risk.transcendent.schemas import CivilizationSurvivabilityForecast

PREFIX = "RTX"


class CivilizationSurvivabilityForecaster:
    """Forecasts civilization survivability under transcendent conditions."""

    def forecast(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}

        factors_input = data.get("factors", [])
        base_index = float(data.get("base_index", 50.0))
        confidence_input = data.get("confidence")

        survivability_factors: list[str] = []
        if isinstance(factors_input, list):
            survivability_factors = [str(f) for f in factors_input if f]

        # Each factor contributes via SHA-256 hash
        factor_scores: list[float] = []
        for factor in survivability_factors:
            h = hashlib.sha256(factor.encode()).hexdigest()
            score = (int(h[:8], 16) % 1000) / 100.0  # 0.0 to 10.0
            factor_scores.append(score)

        factor_bonus = sum(factor_scores) * 0.5 if factor_scores else 0.0
        survivability_index = round(min(100.0, max(0.0, base_index + factor_bonus)), 2)

        # Determine long-term trajectory
        if survivability_index >= 75.0:
            long_term_trajectory = "ascending"
        elif survivability_index >= 40.0:
            long_term_trajectory = "stable"
        elif survivability_index >= 20.0:
            long_term_trajectory = "declining"
        else:
            long_term_trajectory = "collapsing"

        # Forecast confidence
        if confidence_input is not None:
            forecast_confidence = round(min(100.0, max(0.0, float(confidence_input))), 2)
        else:
            forecast_confidence = round(min(100.0, max(10.0, 50.0 + len(survivability_factors) * 3.0)), 2)

        return {
            "survivability_factors": survivability_factors,
            "survivability_index": survivability_index,
            "long_term_trajectory": long_term_trajectory,
            "forecast_confidence": forecast_confidence,
        }

    def to_schema(self, result: dict[str, Any]) -> CivilizationSurvivabilityForecast:
        return CivilizationSurvivabilityForecast(
            survivability_id=f"{PREFIX}-SUV-{uuid.uuid4().hex[:8]}",
            survivability_factors=result["survivability_factors"],
            survivability_index=result["survivability_index"],
            long_term_trajectory=result["long_term_trajectory"],
            forecast_confidence=result["forecast_confidence"],
        )
