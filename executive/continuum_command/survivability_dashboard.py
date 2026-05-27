"""Ecosystem Survivability Dashboard Builder -- tracks ecosystem health across domains."""

from __future__ import annotations

import hashlib
from typing import Any
from uuid import uuid4

from executive.continuum_command.schemas import EcosystemSurvivabilityDashboard


class EcosystemSurvivabilityDashboardBuilder:
    """Builds an ecosystem survivability dashboard with critical ecosystem tracking."""

    def analyze(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyze survivability data and return computed metrics.

        Args:
            data: Dict with optional keys: dashboard_id, tracked_ecosystems,
                  critical_ecosystems, survivability_trend, dashboard_score.

        Returns:
            Dict with computed dashboard metrics.
        """
        if data is None:
            data = {}

        dashboard_id = str(data.get("dashboard_id", f"ECCX-ESD-{uuid4().hex[:8]}"))
        tracked = int(data.get("tracked_ecosystems", 0))
        critical = int(data.get("critical_ecosystems", 0))
        survivability_trend = str(data.get("survivability_trend", "STABLE"))
        dashboard_score = float(data.get("dashboard_score", 0.0))

        # Determine survivability trend
        if tracked > 0:
            critical_ratio = critical / tracked
            if critical_ratio >= 0.5:
                survivability_trend = "CRITICAL"
            elif critical_ratio >= 0.25:
                survivability_trend = "DECLINING"
            elif critical_ratio >= 0.1:
                survivability_trend = "CAUTION"
            elif critical_ratio > 0:
                survivability_trend = "STABLE"
            else:
                survivability_trend = "IMPROVING"
        else:
            survivability_trend = survivability_trend or "STABLE"

        # Compute dashboard score
        if tracked > 0 and dashboard_score == 0.0:
            healthy = tracked - critical
            dashboard_score = min(100.0, (healthy / tracked) * 100.0)

        dashboard_score = min(100.0, max(0.0, dashboard_score))

        # Compute integrity hash
        payload = f"{dashboard_id}:{tracked}:{critical}:{survivability_trend}:{dashboard_score:.2f}"
        dash_hash = hashlib.sha256(payload.encode()).hexdigest()

        return {
            "dashboard_id": dashboard_id,
            "tracked_ecosystems": tracked,
            "critical_ecosystems": critical,
            "survivability_trend": survivability_trend,
            "dashboard_score": round(dashboard_score, 2),
            "dashboard_hash": dash_hash,
        }

    def to_schema(
        self, data: dict[str, Any] | None = None
    ) -> EcosystemSurvivabilityDashboard:
        """Convert analysis result dict to an EcosystemSurvivabilityDashboard schema.

        Args:
            data: Raw analysis data.

        Returns:
            EcosystemSurvivabilityDashboard instance.
        """
        if data is None:
            data = {}
        result = self.analyze(data)
        schema_fields = {
            "dashboard_id": result["dashboard_id"],
            "tracked_ecosystems": result["tracked_ecosystems"],
            "critical_ecosystems": result["critical_ecosystems"],
            "survivability_trend": result["survivability_trend"],
            "dashboard_score": result["dashboard_score"],
        }
        return EcosystemSurvivabilityDashboard(**schema_fields)
