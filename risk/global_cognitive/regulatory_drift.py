"""risk/global_cognitive/regulatory_drift — regulatory drift prediction across jurisdictions"""

from __future__ import annotations

import uuid

from risk.global_cognitive.schemas import RegulatoryDriftPrediction


class RegulatoryDriftPredictor:
    """Predicts regulatory drift across jurisdictions."""

    def predict(self, data: dict | None = None) -> dict:
        data = data or {}

        jurisdiction = data.get("jurisdiction", "unknown")
        current_compliance = data.get("current_compliance_pct", 95.0)
        baseline_compliance = data.get("baseline_compliance_pct", 98.0)
        statutes = data.get("affected_statutes", [])
        legislative_activity = data.get("legislative_activity_index", 0.0)

        drift = baseline_compliance - current_compliance

        if drift < -1:
            direction = "tightening"
        elif drift > 1:
            direction = "loosening"
        else:
            direction = "stable"

        drift_magnitude = abs(drift) + legislative_activity * 5
        gap = max(0.0, baseline_compliance - current_compliance)
        cost = gap * 2000 + legislative_activity * 50000

        return {
            "jurisdiction": jurisdiction,
            "drift_magnitude": round(min(100.0, drift_magnitude), 2),
            "drift_direction": direction,
            "regulatory_gap_pct": round(gap, 2),
            "affected_statutes": statutes,
            "projected_regulatory_cost": round(cost, 2),
        }

    def to_schema(self, result: dict) -> RegulatoryDriftPrediction:
        return RegulatoryDriftPrediction(
            prediction_id=f"RGC-RDP-{uuid.uuid4().hex[:8]}",
            jurisdiction=result["jurisdiction"],
            drift_magnitude=result["drift_magnitude"],
            drift_direction=result["drift_direction"],
            regulatory_gap_pct=result["regulatory_gap_pct"],
            affected_statutes=result["affected_statutes"],
            projected_regulatory_cost=result["projected_regulatory_cost"],
        )
