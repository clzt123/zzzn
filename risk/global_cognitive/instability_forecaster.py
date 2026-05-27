"""risk/global_cognitive/instability_forecaster — sovereign instability forecasting using weighted indicators"""

from __future__ import annotations

import uuid

from risk.global_cognitive.schemas import SovereignInstabilityForecast


class SovereignInstabilityForecaster:
    """Forecasts sovereign instability using weighted indicator analysis."""

    DEFAULT_WEIGHTS = {
        "political_stability": 0.25,
        "economic_health": 0.20,
        "social_unrest": 0.20,
        "regulatory_volatility": 0.15,
        "infrastructure_resilience": 0.10,
        "international_relations": 0.10,
    }

    def forecast(self, data: dict | None = None) -> dict:
        data = data or {}

        region = data.get("sovereign_region", "unknown")
        indicators = data.get("indicators", {})
        horizon = data.get("forecast_horizon_hours", 24)

        weights = data.get("indicator_weights", self.DEFAULT_WEIGHTS)

        score = 0.0
        factors: list[str] = []
        used_weights: dict[str, float] = {}

        for indicator, weight in weights.items():
            value = indicators.get(indicator, 50.0)
            contribution = (100.0 - value) * weight
            score += contribution
            used_weights[indicator] = weight

            if value < 30:
                factors.append(f"Critical {indicator}: {value:.1f}")
            elif value < 50:
                factors.append(f"Concerning {indicator}: {value:.1f}")

        instability = round(min(100.0, score), 2)

        return {
            "sovereign_region": region,
            "instability_score": instability,
            "contributing_factors": factors,
            "forecast_horizon_hours": horizon,
            "confidence_interval": (max(0.0, instability - 10), min(100.0, instability + 10)),
            "indicator_weights": used_weights,
        }

    def to_schema(self, result: dict) -> SovereignInstabilityForecast:
        return SovereignInstabilityForecast(
            forecast_id=f"RGC-SIF-{uuid.uuid4().hex[:8]}",
            sovereign_region=result["sovereign_region"],
            instability_score=result["instability_score"],
            contributing_factors=result["contributing_factors"],
            forecast_horizon_hours=result["forecast_horizon_hours"],
            confidence_interval=result["confidence_interval"],
            indicator_weights=result["indicator_weights"],
        )
