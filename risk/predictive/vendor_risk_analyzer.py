"""risk/predictive/vendor_risk_analyzer — vendor dependency risk analysis"""

from __future__ import annotations

import uuid

from risk.predictive.schemas import VendorDependencyRisk


class VendorDependencyRiskAnalyzer:
    """Analyzes vendor dependency risk including SPOF detection."""

    def analyze(self, data: dict | None = None) -> dict:
        data = data or {}

        vendor = data.get("vendor_name", "unknown")
        depth = data.get("dependency_depth", 1)
        alternatives = data.get("alternative_vendors", [])
        sla = data.get("sla_pct", 99.0)
        history = data.get("incident_history", 0)

        is_spof = depth > 0 and len(alternatives) == 0
        risk = (100 - sla) * 0.4 + history * 5 * 0.3 + depth * 10 * 0.3

        return {
            "vendor_name": vendor,
            "dependency_depth": depth,
            "single_point_of_failure": is_spof,
            "risk_score": round(min(100.0, risk), 2),
            "alternative_vendors": alternatives,
        }

    def to_schema(self, result: dict) -> VendorDependencyRisk:
        return VendorDependencyRisk(
            risk_id=f"RP-VENDOR-{uuid.uuid4().hex[:8]}",
            vendor_name=result["vendor_name"],
            dependency_depth=result["dependency_depth"],
            single_point_of_failure=result["single_point_of_failure"],
            risk_score=result["risk_score"],
            alternative_vendors=result["alternative_vendors"],
        )
