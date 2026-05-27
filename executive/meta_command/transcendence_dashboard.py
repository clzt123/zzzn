"""Ecosystem Transcendence Dashboard Builder — tracks ecosystem transcendence vs stagnation."""

from __future__ import annotations

from typing import Any

from executive.meta_command.schemas import EcosystemTranscendenceDashboard


class EcosystemTranscendenceDashboardBuilder:
    """Builds a dashboard for ecosystem transcendence monitoring."""

    def build(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Build transcendence dashboard data and return computed metrics.

        Args:
            data: Dict with optional keys: dashboard_id, transcending_ecosystems,
                  stagnant_ecosystems, transcendence_trend, dashboard_completeness.

        Returns:
            Dict with computed dashboard metrics.
        """
        if data is None:
            data = {}

        dashboard_id = data.get("dashboard_id", None)
        transcending_ecosystems = int(data.get("transcending_ecosystems", 0))
        stagnant_ecosystems = int(data.get("stagnant_ecosystems", 0))
        transcendence_trend = str(data.get("transcendence_trend", "STABLE"))
        dashboard_completeness = float(data.get("dashboard_completeness", 0.0))

        # Auto-compute completeness based on ecosystem coverage
        total_eco = transcending_ecosystems + stagnant_ecosystems
        if total_eco > 0:
            dashboard_completeness = min(
                100.0,
                (transcending_ecosystems / total_eco) * 100.0,
            )

        # Auto-derive trend
        if "transcending_ecosystems" in data and "transcendence_trend" not in data:
            if total_eco > 0:
                ratio = transcending_ecosystems / total_eco
                if ratio >= 0.8:
                    transcendence_trend = "ASCENDING"
                elif ratio >= 0.5:
                    transcendence_trend = "STABLE"
                elif ratio >= 0.2:
                    transcendence_trend = "DECLINING"
                else:
                    transcendence_trend = "CRITICAL"

        return {
            "dashboard_id": dashboard_id or "EMC-DSH-0001",
            "transcending_ecosystems": transcending_ecosystems,
            "stagnant_ecosystems": stagnant_ecosystems,
            "transcendence_trend": transcendence_trend,
            "dashboard_completeness": round(dashboard_completeness, 2),
        }

    def to_schema(
        self, data: dict[str, Any] | None = None
    ) -> EcosystemTranscendenceDashboard:
        """Convert build result dict to an EcosystemTranscendenceDashboard schema.

        Args:
            data: Raw build data.

        Returns:
            EcosystemTranscendenceDashboard instance.
        """
        result = self.build(data)
        return EcosystemTranscendenceDashboard(**result)
