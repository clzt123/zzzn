"""executive/worldwide/risk_forecast — forecasts cascading risk across the federation"""

from __future__ import annotations

import uuid

from executive.worldwide.schemas import CascadingRiskForecast


class CascadingRiskForecaster:
    """Forecasts cascading failure risks across the global federation."""

    def forecast(
        self,
        risk_sources: list[dict] | None = None,
        dependencies: dict[str, list[str]] | None = None,
    ) -> CascadingRiskForecast:
        risk_sources = risk_sources or []
        dependencies = dependencies or {}

        predicted_cascades: list[dict] = []
        high_risk_regions: list[str] = []
        recommended_preventions: list[str] = []

        # Analyze each risk source
        total_risk_score = 0.0
        for source in risk_sources:
            region = source.get("region", "unknown")
            risk_level = source.get("risk_level", 0.0)
            source_type = source.get("type", "unknown")

            total_risk_score += risk_level

            if risk_level >= 60.0:
                high_risk_regions.append(region)

            # Check for cascading potential through dependencies
            dependents = dependencies.get(region, [])
            if dependents and risk_level >= 40.0:
                cascade = {
                    "source_region": region,
                    "source_type": source_type,
                    "risk_level": risk_level,
                    "affected_regions": dependents,
                    "cascade_probability": min(1.0, risk_level / 100.0 + 0.1),
                }
                predicted_cascades.append(cascade)

        # Compute overall risk score
        if risk_sources:
            risk_score = total_risk_score / len(risk_sources)
        else:
            risk_score = 0.0

        # Compute probability of global outage
        if predicted_cascades:
            # Higher probability based on number of cascades and their risk levels
            cascade_probs = [c["cascade_probability"] for c in predicted_cascades]
            probability_of_global_outage = min(1.0, sum(cascade_probs) / len(cascade_probs))
        else:
            probability_of_global_outage = 0.0

        # Generate recommended preventions
        if high_risk_regions:
            recommended_preventions.append(
                f"Isolate and stabilize {len(high_risk_regions)} high-risk region(s): {', '.join(high_risk_regions[:3])}"
            )
        if predicted_cascades:
            recommended_preventions.append(
                "Activate cross-region fail-safes for regions with cascading potential"
            )
        if probability_of_global_outage > 0.3:
            recommended_preventions.append(
                "URGENT: Global outage risk elevated - initiate emergency federation protocols"
            )
        if not recommended_preventions:
            recommended_preventions.append("No preventive actions required - risk levels nominal")

        return CascadingRiskForecast(
            forecast_id=f"risk-forecast-{uuid.uuid4().hex[:8]}",
            risk_score=round(risk_score, 2),
            predicted_cascades=predicted_cascades,
            high_risk_regions=high_risk_regions,
            probability_of_global_outage=round(probability_of_global_outage, 4),
            recommended_preventions=recommended_preventions,
        )

    def is_high_risk(self, forecast: CascadingRiskForecast, threshold: float = 60.0) -> bool:
        return forecast.risk_score >= threshold
