"""sovereign/governance/sovereignty_validator — AI sovereignty validation engine"""

from __future__ import annotations

import hashlib
import uuid

from sovereign.governance.schemas import RegulatoryRiskAssessment


class AISovereigntyValidator:
    """Validates AI sovereignty posture and produces regulatory risk assessments."""

    def validate(self, data: dict | None = None) -> dict:
        data = data or {}
        region = data.get("region", "global")
        ai_models = data.get("ai_models", [])
        data_residency = data.get("data_residency", "compliant")
        cross_border_transfers = data.get("cross_border_transfers", 0)

        risk_category = "compliant" if data_residency == "compliant" else "high_risk"
        severity = 0.0 if data_residency == "compliant" else 75.0
        if cross_border_transfers > 3:
            severity = min(100.0, severity + cross_border_transfers * 10)

        return {
            "risk_category": risk_category,
            "severity_score": severity,
            "affected_regions": [region],
            "regulation_refs": data.get("regulation_refs", []),
            "mitigation_actions": ["audit_data_residency", "review_cross_border_transfers"],
            "residual_risk_pct": round(100.0 - severity * 0.5, 2),
        }

    def to_schema(self, result: dict) -> RegulatoryRiskAssessment:
        return RegulatoryRiskAssessment(
            assessment_id=f"SVG-RRA-{uuid.uuid4().hex[:8]}",
            risk_category=result.get("risk_category", "compliance"),
            severity_score=result.get("severity_score", 0.0),
            affected_regions=result.get("affected_regions", []),
            regulation_refs=result.get("regulation_refs", []),
            mitigation_actions=result.get("mitigation_actions", []),
            residual_risk_pct=result.get("residual_risk_pct", 100.0),
        )
