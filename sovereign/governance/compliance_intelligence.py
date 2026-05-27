"""sovereign/governance/compliance_intelligence — regulatory compliance intelligence analyzer"""

from __future__ import annotations

import uuid

from sovereign.governance.schemas import ComplianceMatrix


class RegulatoryComplianceIntelligence:
    """Analyzes multi-jurisdiction regulatory compliance across governed regions."""

    def analyze(self, data: dict | None = None) -> dict:
        data = data or {}
        regions = data.get("governed_regions", [])
        frameworks = data.get("regulatory_frameworks", {})
        violations = data.get("violations", 0)

        total_frameworks = len(frameworks) or 1
        score = max(0.0, 100.0 - (violations * 100.0 / total_frameworks))

        return {
            "governed_regions": regions,
            "regulatory_frameworks": frameworks,
            "compliance_score_pct": round(score, 2),
            "violation_count": violations,
            "remediation_required": violations > 0,
        }

    def to_schema(self, result: dict) -> ComplianceMatrix:
        return ComplianceMatrix(
            matrix_id=f"SVG-CM-{uuid.uuid4().hex[:8]}",
            governed_regions=result.get("governed_regions", []),
            regulatory_frameworks=result.get("regulatory_frameworks", {}),
            compliance_score_pct=result.get("compliance_score_pct", 100.0),
            violation_count=result.get("violation_count", 0),
            remediation_required=result.get("remediation_required", False),
        )
