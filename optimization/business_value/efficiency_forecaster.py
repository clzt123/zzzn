from __future__ import annotations

from typing import Any, Dict, Optional

from .schemas import OperationalEfficiencyForecast, PREFIX


class OperationalEfficiencyForecaster:
    """Forecasts operational efficiency gains for business value."""

    def __init__(self) -> None:
        pass

    def _extract_tenant_id(self, data: Optional[Dict[str, Any]]) -> str:
        if data and isinstance(data, dict):
            return str(data.get("tenant_id", "default"))
        return "default"

    def run(self, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        tenant_id = self._extract_tenant_id(data)
        horizon_days = 0.0
        trajectory: list[str] = []

        if data and isinstance(data, dict):
            horizon_days = float(data.get("forecast_horizon_days", 0.0))
            trajectory = list(data.get("efficiency_trajectory", []))

        horizon_days = max(horizon_days, 0.0)
        predicted_gain = min(horizon_days / 365.0, 1.0) if horizon_days > 0 else 0.0
        confidence = min(len(trajectory) / 5.0, 1.0) if trajectory else 0.5

        return {
            "tenant_id": tenant_id,
            "forecast_horizon_days": horizon_days,
            "predicted_efficiency_gain": predicted_gain,
            "forecast_confidence": confidence,
            "efficiency_trajectory": trajectory,
        }

    def to_schema(self, result: Dict[str, Any]) -> OperationalEfficiencyForecast:
        return OperationalEfficiencyForecast(
            forecast_horizon_days=result["forecast_horizon_days"],
            predicted_efficiency_gain=result["predicted_efficiency_gain"],
            forecast_confidence=result["forecast_confidence"],
            efficiency_trajectory=result.get("efficiency_trajectory", []),
            tenant_id=result.get("tenant_id", "default"),
        )
