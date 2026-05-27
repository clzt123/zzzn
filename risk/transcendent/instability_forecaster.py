"""risk/transcendent/instability_forecaster — meta-ecosystem instability forecasting"""

from __future__ import annotations

import hashlib
import uuid
from typing import Any

from risk.transcendent.schemas import MetaEcosystemInstabilityForecast

PREFIX = "RTX"


class MetaEcosystemInstabilityForecaster:
    """Forecasts meta-ecosystem instability across intelligence domains."""

    def forecast(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}

        drivers_input = data.get("drivers", [])
        base_index = float(data.get("base_index", 0.0))
        horizon_input = data.get("horizon_months")

        instability_drivers: list[str] = []
        if isinstance(drivers_input, list):
            instability_drivers = [str(d) for d in drivers_input if d]

        # Hash each driver for entropy-weighted contribution
        driver_weights: list[float] = []
        for driver in instability_drivers:
            h = hashlib.sha256(driver.encode()).hexdigest()
            weight = (int(h[:8], 16) % 500) / 100.0  # 0.0 to 5.0
            driver_weights.append(weight)

        driver_contribution = sum(driver_weights) if driver_weights else 0.0
        instability_index = round(min(100.0, max(0.0, base_index + driver_contribution)), 2)

        # Forecast horizon: shorter as instability increases
        if horizon_input is not None:
            forecast_horizon_months = round(max(1.0, float(horizon_input)), 1)
        else:
            forecast_horizon_months = round(max(3.0, 24.0 * (1.0 - instability_index / 200.0)), 1)

        # Stability margin: inverse of instability with safety buffer
        stability_margin = round(max(0.0, 100.0 - instability_index - len(instability_drivers) * 2.0), 2)

        return {
            "instability_drivers": instability_drivers,
            "instability_index": instability_index,
            "forecast_horizon_months": forecast_horizon_months,
            "stability_margin": stability_margin,
        }

    def to_schema(self, result: dict[str, Any]) -> MetaEcosystemInstabilityForecast:
        return MetaEcosystemInstabilityForecast(
            forecast_id=f"{PREFIX}-MIF-{uuid.uuid4().hex[:8]}",
            instability_drivers=result["instability_drivers"],
            instability_index=result["instability_index"],
            forecast_horizon_months=result["forecast_horizon_months"],
            stability_margin=result["stability_margin"],
        )
