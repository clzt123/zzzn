"""risk/predictive/saturation_forecaster — operational saturation forecasting"""

from __future__ import annotations

import uuid

from risk.predictive.schemas import OperationalSaturationForecast


class OperationalSaturationForecaster:
    """Forecasts operational resource saturation with headroom analysis."""

    def forecast(self, data: dict | None = None) -> dict:
        data = data or {}

        resource = data.get("resource_type", "unknown")
        current = data.get("current_utilization_pct", 50.0)
        growth_rate = data.get("monthly_growth_pct", 5.0)
        capacity = data.get("max_capacity", 100.0)

        headroom = max(0.0, capacity - current)

        # Simple linear projection
        if growth_rate > 0:
            months_to_saturation = headroom / growth_rate
        else:
            months_to_saturation = float("inf")

        if months_to_saturation < 3:
            recommendation = f"URGENT: Scale {resource} within {months_to_saturation:.1f} months"
        elif months_to_saturation < 12:
            recommendation = f"Plan scaling {resource} within {months_to_saturation:.0f} months"
        else:
            recommendation = f"No immediate scaling needed for {resource}"

        return {
            "resource_type": resource,
            "current_utilization_pct": current,
            "projected_saturation_date": f"{months_to_saturation:.1f} months" if months_to_saturation != float("inf") else "N/A",
            "headroom_pct": round(headroom, 2),
            "scaling_recommendation": recommendation,
        }

    def to_schema(self, result: dict) -> OperationalSaturationForecast:
        return OperationalSaturationForecast(
            forecast_id=f"RP-SAT-{uuid.uuid4().hex[:8]}",
            resource_type=result["resource_type"],
            current_utilization_pct=result["current_utilization_pct"],
            projected_saturation_date=result["projected_saturation_date"],
            headroom_pct=result["headroom_pct"],
            scaling_recommendation=result["scaling_recommendation"],
        )
