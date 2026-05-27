"""risk/predictive/risk_score_calculator — enterprise risk score calculator"""

from __future__ import annotations


class EnterpriseRiskScoreCalculator:
    """Calculates overall enterprise risk score from multiple risk dimensions."""

    WEIGHTS = {
        "cascading": 0.25,
        "instability": 0.20,
        "vendor": 0.15,
        "governance_drift": 0.15,
        "saturation": 0.15,
        "collapse": 0.10,
    }

    def calculate(self, risk_scores: dict[str, float] | None = None) -> dict:
        risk_scores = risk_scores or {}

        weighted_sum = 0.0
        total_weight = 0.0
        breakdown: dict[str, float] = {}

        for category, weight in self.WEIGHTS.items():
            score = risk_scores.get(category, 0.0)
            weighted_sum += score * weight
            total_weight += weight
            breakdown[category] = score

        overall = weighted_sum / total_weight if total_weight > 0 else 0.0

        severity = "low"
        if overall >= 60:
            severity = "critical"
        elif overall >= 40:
            severity = "high"
        elif overall >= 20:
            severity = "medium"

        return {
            "overall_risk_score": round(overall, 2),
            "severity": severity,
            "breakdown": breakdown,
            "dominant_risk": max(breakdown, key=breakdown.get) if breakdown else "none",
        }
