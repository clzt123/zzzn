"""risk/predictive/governance_drift_detector — governance drift risk detection"""

from __future__ import annotations

import uuid

from risk.predictive.schemas import GovernanceDriftRisk


class GovernanceDriftRiskDetector:
    """Detects governance drift risk by comparing current vs baseline compliance."""

    def detect(self, data: dict | None = None) -> dict:
        data = data or {}

        area = data.get("policy_area", "unknown")
        current = data.get("current_compliance_pct", 95.0)
        baseline = data.get("baseline_compliance_pct", 98.0)

        drift = baseline - current

        if drift < -1:
            direction = "tightening"
        elif drift > 1:
            direction = "loosening"
        else:
            direction = "stable"

        drift_magnitude = abs(drift)
        gap = max(0.0, baseline - current)

        return {
            "policy_area": area,
            "drift_magnitude": round(drift_magnitude, 2),
            "drift_direction": direction,
            "compliance_gap_pct": round(gap, 2),
            "remediation_cost_estimate": round(gap * 1000, 0),
        }

    def to_schema(self, result: dict) -> GovernanceDriftRisk:
        return GovernanceDriftRisk(
            risk_id=f"RP-DRIFT-{uuid.uuid4().hex[:8]}",
            policy_area=result["policy_area"],
            drift_magnitude=result["drift_magnitude"],
            drift_direction=result["drift_direction"],
            compliance_gap_pct=result["compliance_gap_pct"],
            remediation_cost_estimate=result["remediation_cost_estimate"],
        )
