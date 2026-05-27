"""executive/intelligence_mesh/predictive_risk — predictive enterprise risk analysis"""

from __future__ import annotations

import uuid

from executive.intelligence_mesh.schemas import PredictiveEnterpriseRisk


class PredictiveEnterpriseRiskAnalyzer:
    """Analyzes predictive enterprise risk across all dimensions."""

    def analyze(self, data: dict | None = None) -> dict:
        data = data or {}

        score = data.get("enterprise_risk_score", 0.0)
        categories = data.get("risk_categories", {})
        top = max(categories, key=categories.get) if categories else "none"
        momentum = data.get("risk_momentum", "steady")

        return {
            "enterprise_risk_score": score,
            "top_risk_category": top,
            "risk_momentum": momentum,
            "mitigation_readiness_pct": data.get("mitigation_readiness_pct", 0.0),
        }

    def to_schema(self, result: dict) -> PredictiveEnterpriseRisk:
        return PredictiveEnterpriseRisk(
            risk_id=f"EIM-RISK-{uuid.uuid4().hex[:8]}",
            enterprise_risk_score=result["enterprise_risk_score"],
            top_risk_category=result["top_risk_category"],
            risk_momentum=result["risk_momentum"],
            mitigation_readiness_pct=result["mitigation_readiness_pct"],
        )
