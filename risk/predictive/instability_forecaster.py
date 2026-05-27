"""risk/predictive/instability_forecaster — regional instability forecasting"""

from __future__ import annotations

import uuid

from risk.predictive.schemas import RegionalInstabilityForecast


class RegionalInstabilityForecaster:
    """Forecasts regional instability based on leading indicators."""

    def forecast(self, data: dict | None = None) -> dict:
        data = data or {}

        region = data.get("region_id", "unknown")
        incident_rate = data.get("incident_rate", 0.0)
        error_budget_burn = data.get("error_budget_burn_pct", 0.0)
        change_failure_rate = data.get("change_failure_rate", 0.0)
        dependency_health = data.get("dependency_health", 100.0)

        instability = (
            incident_rate * 0.30
            + error_budget_burn * 0.25
            + change_failure_rate * 0.20
            + (100 - dependency_health) * 0.25
        )

        factors: list[str] = []
        if incident_rate > 5:
            factors.append(f"High incident rate: {incident_rate}")
        if error_budget_burn > 50:
            factors.append(f"Error budget burn: {error_budget_burn}%")
        if change_failure_rate > 10:
            factors.append(f"Change failure rate: {change_failure_rate}%")
        if dependency_health < 80:
            factors.append(f"Low dependency health: {dependency_health}%")

        return {
            "region_id": region,
            "instability_score": round(min(100.0, instability), 2),
            "contributing_factors": factors,
            "forecast_horizon_hours": data.get("forecast_horizon_hours", 24),
            "confidence_interval": (max(0.0, instability - 10), min(100.0, instability + 10)),
        }

    def to_schema(self, result: dict) -> RegionalInstabilityForecast:
        return RegionalInstabilityForecast(
            forecast_id=f"RP-INSTAB-{uuid.uuid4().hex[:8]}",
            region_id=result["region_id"],
            instability_score=result["instability_score"],
            contributing_factors=result["contributing_factors"],
            forecast_horizon_hours=result["forecast_horizon_hours"],
            confidence_interval=result["confidence_interval"],
        )
