"""Civilization Posture Analyzer — analyzes region statuses for civilization posture."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from executive.civilization_command.schemas import CivilizationCommandPosture


class CivilizationPostureAnalyzer:
    """Analyzes region statuses and produces a civilization posture assessment."""

    def analyze(self, data: dict[str, Any]) -> dict[str, Any]:
        """Analyze posture data and return computed metrics.

        Args:
            data: Dict with optional keys: posture_id, civilization_regions,
                  stable_regions, degraded_regions, critical_regions, posture_trend.

        Returns:
            Dict with computed posture metrics.
        """
        posture_id = data.get("posture_id", "CCP-0001")
        civilization_regions = int(data.get("civilization_regions", 0))
        stable_regions = int(data.get("stable_regions", 0))
        degraded_regions = int(data.get("degraded_regions", 0))
        critical_regions = int(data.get("critical_regions", 0))
        posture_trend = str(data.get("posture_trend", "STABLE"))

        total = civilization_regions
        if total == 0:
            total = stable_regions + degraded_regions + critical_regions
            if total == 0:
                total = 1  # avoid division by zero for default state

        if stable_regions == total:
            overall_status = "OPTIMAL"
        elif critical_regions > 0:
            overall_status = "CRITICAL"
        elif degraded_regions > stable_regions:
            overall_status = "DEGRADED"
        elif degraded_regions > 0:
            overall_status = "DEGRADING"
        else:
            overall_status = "STABLE"

        return {
            "posture_id": posture_id,
            "overall_status": overall_status,
            "civilization_regions": civilization_regions,
            "stable_regions": stable_regions,
            "degraded_regions": degraded_regions,
            "critical_regions": critical_regions,
            "posture_trend": posture_trend,
            "last_updated": datetime.utcnow(),
        }

    def to_schema(self, data: dict[str, Any]) -> CivilizationCommandPosture:
        """Convert analysis result dict to a CivilizationCommandPosture schema.

        Args:
            data: Raw analysis data.

        Returns:
            CivilizationCommandPosture instance.
        """
        result = self.analyze(data)
        return CivilizationCommandPosture(**result)
