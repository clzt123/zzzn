"""executive/sovereign_command/systemic_risk_forecaster.py — systemic risk forecasting engine"""

from __future__ import annotations

import uuid

from executive.sovereign_command.schemas import SystemicRiskForecast


class SystemicRiskForecaster:
    """Forecasts enterprise-wide systemic risk aggregating all risk dimensions."""

    def forecast(self, data: dict | None = None) -> dict:
        data = data or {}
        risk_scores = data.get("risk_scores", {})
        domains = data.get("affected_domains", [])
        horizon = data.get("forecast_horizon_days", 90)

        if risk_scores:
            avg_risk = sum(risk_scores.values()) / len(risk_scores)
        else:
            avg_risk = 0.0

        cascade_prob = min(100.0, avg_risk * 1.2)
        confidence = max(80.0, 100.0 - len(domains) * 3)

        return {
            "systemic_risk_index": round(avg_risk, 2),
            "cascade_probability_pct": round(cascade_prob, 2),
            "affected_domains": domains,
            "forecast_horizon_days": horizon,
            "confidence_interval": round(confidence, 2),
        }

    def to_schema(self, result: dict) -> SystemicRiskForecast:
        return SystemicRiskForecast(
            forecast_id=f"ESC-SRF-{uuid.uuid4().hex[:8]}",
            systemic_risk_index=result.get("systemic_risk_index", 0.0),
            cascade_probability_pct=result.get("cascade_probability_pct", 0.0),
            affected_domains=result.get("affected_domains", []),
            forecast_horizon_days=result.get("forecast_horizon_days", 90),
            confidence_interval=result.get("confidence_interval", 95.0),
        )
