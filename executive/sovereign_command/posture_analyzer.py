"""executive/sovereign_command/posture_analyzer — sovereign operational posture analyzer"""

from __future__ import annotations

import uuid

from executive.sovereign_command.schemas import SovereignOperationalPosture


class SovereignOperationalPostureAnalyzer:
    """Analyzes sovereign operational posture across all governed regions."""

    def analyze(self, data: dict | None = None) -> dict:
        data = data or {}
        region_statuses = data.get("region_statuses", {})

        degraded = sum(1 for s in region_statuses.values() if s == "degraded")
        critical = sum(1 for s in region_statuses.values() if s == "critical")

        if critical > 0:
            status = "critical"
        elif degraded > 0:
            status = "degraded"
        else:
            status = "stable"

        trend = "improving" if degraded + critical == 0 else "declining" if critical > 0 else "steady"

        return {
            "overall_status": status,
            "regions_monitored": len(region_statuses),
            "regions_degraded": degraded,
            "regions_critical": critical,
            "posture_trend": trend,
        }

    def to_schema(self, result: dict) -> SovereignOperationalPosture:
        return SovereignOperationalPosture(
            posture_id=f"ESC-SOP-{uuid.uuid4().hex[:8]}",
            overall_status=result.get("overall_status", "stable"),
            regions_monitored=result.get("regions_monitored", 0),
            regions_degraded=result.get("regions_degraded", 0),
            regions_critical=result.get("regions_critical", 0),
            posture_trend=result.get("posture_trend", "steady"),
        )
