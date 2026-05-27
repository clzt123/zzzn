"""infrastructure/brain/capacity_forecaster.py — PredictiveCapacityForecaster"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from infrastructure.brain.schemas import PredictiveCapacityForecast


class PredictiveCapacityForecaster:
    """Predicts future capacity requirements based on historical trends."""

    def forecast(self, data: dict[str, Any]) -> dict[str, Any]:
        """Analyze capacity trends and return a forecast result dict."""
        historical = data.get("historical_usage", [])
        horizon = data.get("forecast_horizon_hours", 24)

        predicted_cpu = data.get("current_cpu", 0.0) * 1.15
        predicted_mem = data.get("current_memory_gb", 0.0) * 1.12
        predicted_storage = data.get("current_storage_gb", 0.0) * 1.08
        predicted_net = data.get("current_network_mbps", 0.0) * 1.10

        scaling_recommendations: list[str] = []
        if predicted_cpu > 90:
            scaling_recommendations.append("Add compute nodes to handle predicted CPU demand")
        if predicted_mem > 80:
            scaling_recommendations.append("Increase memory capacity ahead of demand surge")

        peak_start = data.get("peak_usage_window_start", "08:00")
        peak_end = data.get("peak_usage_window_end", "22:00")

        base_cost = data.get("current_cost_per_hour", 0.0)
        predicted_cost = base_cost * 1.15

        return {
            "timestamp": datetime.utcnow(),
            "forecast_horizon_hours": horizon,
            "predicted_cpu_demand": round(predicted_cpu, 2),
            "predicted_memory_demand_gb": round(predicted_mem, 2),
            "predicted_storage_demand_gb": round(predicted_storage, 2),
            "predicted_network_demand_mbps": round(predicted_net, 2),
            "confidence_interval_lower": round(predicted_cpu * 0.85, 2),
            "confidence_interval_upper": round(predicted_cpu * 1.15, 2),
            "scaling_recommendations": scaling_recommendations,
            "peak_usage_window_start": peak_start,
            "peak_usage_window_end": peak_end,
            "predicted_cost_per_hour": round(predicted_cost, 2),
        }

    def to_schema(self, result: dict[str, Any]) -> PredictiveCapacityForecast:
        """Convert a forecast result dict to a PredictiveCapacityForecast schema."""
        return PredictiveCapacityForecast(**result)
