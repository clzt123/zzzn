"""risk/civilization/instability_forecaster — ecosystem instability forecasting with resilience buffer"""

from __future__ import annotations

import uuid

from risk.civilization.schemas import EcosystemInstabilityForecast

PREFIX = "RCV"


class EcosystemInstabilityForecaster:
    """Projects ecosystem instability and computes resilience buffer."""

    def forecast(self, data: dict | None = None) -> dict:
        data = data or {}

        ecosystem_ref = data.get("ecosystem_ref", "unknown")
        components = data.get("components", {})
        horizon_override = data.get("horizon_override_days", 0)

        # Analyze vulnerable components
        vulnerable: list[str] = []
        total_instability = 0.0
        for name, score in components.items():
            if isinstance(score, (int, float)):
                if score > 40.0:
                    vulnerable.append(name)
                total_instability += float(score)

        num_comps = max(len(components), 1)
        avg_instability = total_instability / num_comps
        instability_prob = min(100.0, round(avg_instability, 2))

        # Forecast horizon
        if horizon_override > 0:
            horizon_days = horizon_override
        elif instability_prob > 60:
            horizon_days = 30
        elif instability_prob > 30:
            horizon_days = 90
        else:
            horizon_days = 180

        # Resilience buffer
        resilience = max(0.0, 100.0 - instability_prob)

        return {
            "ecosystem_ref": str(ecosystem_ref),
            "instability_probability": instability_prob,
            "vulnerable_components": vulnerable,
            "forecast_horizon_days": horizon_days,
            "resilience_buffer_pct": round(resilience, 2),
        }

    def to_schema(self, result: dict) -> EcosystemInstabilityForecast:
        return EcosystemInstabilityForecast(
            forecast_id=f"{PREFIX}-EIF-{uuid.uuid4().hex[:8]}",
            ecosystem_ref=result["ecosystem_ref"],
            instability_probability=result["instability_probability"],
            vulnerable_components=result["vulnerable_components"],
            forecast_horizon_days=result["forecast_horizon_days"],
            resilience_buffer_pct=result["resilience_buffer_pct"],
        )
