"""infrastructure/brain/risk_forecaster.py — InfrastructureRiskForecaster"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from infrastructure.brain.schemas import InfrastructureRiskForecast


class InfrastructureRiskForecaster:
    """Forecasts infrastructure risks and predicts potential failures."""

    def forecast(self, data: dict[str, Any]) -> dict[str, Any]:
        """Analyze risk data and return a risk forecast result dict."""
        risk_categories = data.get("risk_categories", {"hardware": "medium", "network": "low", "security": "medium"})
        high_risk_assets = data.get("high_risk_assets", [])
        predicted_failures = data.get("predicted_failures", [])

        risk_levels = {"critical": 4, "high": 3, "medium": 2, "low": 1}
        max_risk = max((risk_levels.get(str(v).lower(), 1) for v in risk_categories.values()), default=1)

        overall_risk = "low"
        if max_risk >= 4:
            overall_risk = "critical"
        elif max_risk == 3:
            overall_risk = "high"
        elif max_risk == 2:
            overall_risk = "medium"

        mtbf = data.get("mean_time_between_failures_hours", 720.0)
        mttr = data.get("mean_time_to_recover_minutes", 45.0)
        vuln_count = data.get("vulnerability_count", len(high_risk_assets))
        patch_compliance = data.get("patch_compliance_percent", 95.0)
        incident_prob = (vuln_count / max(1, 100)) * 100.0 * (100.0 - patch_compliance) / 100.0

        cost_at_risk = data.get("cost_at_risk", vuln_count * 5000.0)

        mitigation: list[str] = []
        if vuln_count > 0:
            mitigation.append(f"Patch {vuln_count} identified vulnerability(s)")
        if patch_compliance < 100:
            mitigation.append("Improve patch compliance through automated updates")
        if mtbf < 720:
            mitigation.append("Investigate hardware aging and plan replacements")

        return {
            "timestamp": datetime.utcnow(),
            "overall_risk_level": overall_risk,
            "risk_categories": risk_categories,
            "high_risk_assets": high_risk_assets,
            "predicted_failures": predicted_failures,
            "mean_time_between_failures_hours": mtbf,
            "mean_time_to_recover_minutes": mttr,
            "vulnerability_count": vuln_count,
            "patch_compliance_percent": patch_compliance,
            "security_incident_probability": round(min(100.0, incident_prob), 2),
            "cost_at_risk": cost_at_risk,
            "mitigation_actions": mitigation,
            "forecast_window_days": data.get("forecast_window_days", 30),
        }

    def to_schema(self, result: dict[str, Any]) -> InfrastructureRiskForecast:
        """Convert a risk forecast result dict to an InfrastructureRiskForecast schema."""
        return InfrastructureRiskForecast(**result)
