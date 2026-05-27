"""Existential Risk Dashboard Builder — builds existential risk dashboard."""

from __future__ import annotations

from typing import Any

from executive.civilization_command.schemas import ExistentialRiskDashboard


class ExistentialRiskDashboardBuilder:
    """Builds an existential risk dashboard from risk category data."""

    def build(self, data: dict[str, Any]) -> dict[str, Any]:
        """Build existential risk dashboard.

        Args:
            data: Dict with optional keys: dashboard_id, risk_categories,
                  severity_distribution, mitigated_risks, unmitigated_risks.

        Returns:
            Dict with computed dashboard metrics.
        """
        dashboard_id = data.get("dashboard_id", "ERD-0001")
        risk_categories = list(data.get("risk_categories", []))
        severity_distribution = dict(data.get("severity_distribution", {}))
        mitigated_risks = int(data.get("mitigated_risks", 0))
        unmitigated_risks = int(data.get("unmitigated_risks", 0))

        total_risks = mitigated_risks + unmitigated_risks
        if total_risks > 0:
            dashboard_score = round(
                mitigated_risks / total_risks * 100.0, 2
            )
        else:
            dashboard_score = 0.0

        return {
            "dashboard_id": dashboard_id,
            "risk_categories": risk_categories,
            "severity_distribution": severity_distribution,
            "mitigated_risks": mitigated_risks,
            "unmitigated_risks": unmitigated_risks,
            "dashboard_score": dashboard_score,
        }

    def to_schema(self, data: dict[str, Any]) -> ExistentialRiskDashboard:
        """Convert build result dict to an ExistentialRiskDashboard schema."""
        result = self.build(data)
        return ExistentialRiskDashboard(**result)
