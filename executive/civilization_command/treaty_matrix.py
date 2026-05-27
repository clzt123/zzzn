"""Governance Treaty Matrix Analyzer — analyzes treaty compliance matrix."""

from __future__ import annotations

from typing import Any

from executive.civilization_command.schemas import GovernanceTreatyMatrix


class GovernanceTreatyMatrixAnalyzer:
    """Analyzes treaty compliance data and produces a governance treaty matrix."""

    def analyze(self, data: dict[str, Any]) -> dict[str, Any]:
        """Analyze treaty data.

        Args:
            data: Dict with optional keys: matrix_id, total_treaties,
                  active_treaties, treaty_violations, pending_ratifications.

        Returns:
            Dict with computed treaty metrics.
        """
        matrix_id = data.get("matrix_id", "GTM-0001")
        total_treaties = int(data.get("total_treaties", 0))
        active_treaties = int(data.get("active_treaties", 0))
        treaty_violations = int(data.get("treaty_violations", 0))
        pending_ratifications = int(data.get("pending_ratifications", 0))

        if total_treaties > 0:
            treaty_compliance_pct = round(
                (active_treaties - treaty_violations) / total_treaties * 100.0, 2
            )
            treaty_compliance_pct = max(0.0, treaty_compliance_pct)
        else:
            treaty_compliance_pct = 0.0

        return {
            "matrix_id": matrix_id,
            "total_treaties": total_treaties,
            "active_treaties": active_treaties,
            "treaty_violations": treaty_violations,
            "treaty_compliance_pct": treaty_compliance_pct,
            "pending_ratifications": pending_ratifications,
        }

    def to_schema(self, data: dict[str, Any]) -> GovernanceTreatyMatrix:
        """Convert analysis result dict to a GovernanceTreatyMatrix schema."""
        result = self.analyze(data)
        return GovernanceTreatyMatrix(**result)
