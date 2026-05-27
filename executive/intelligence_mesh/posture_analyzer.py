"""executive/intelligence_mesh/posture_analyzer — enterprise posture analysis"""

from __future__ import annotations

import uuid

from executive.intelligence_mesh.schemas import EnterprisePostureMap


class EnterprisePostureAnalyzer:
    """Analyzes enterprise-wide posture across all regions."""

    def analyze(self, data: dict | None = None) -> dict:
        data = data or {}

        regions = data.get("region_statuses", {})
        status_counts: dict[str, int] = {"healthy": 0, "degraded": 0, "critical": 0, "unknown": 0}
        for status in regions.values():
            status_counts[status] = status_counts.get(status, 0) + 1

        if status_counts["critical"] > 0:
            global_status = "critical"
        elif status_counts["degraded"] > 0:
            global_status = "degraded"
        elif status_counts["healthy"] > 0:
            global_status = "healthy"
        else:
            global_status = "unknown"

        trend_map = data.get("trend", "stable")
        return {
            "total_regions": len(regions),
            "regions_by_status": status_counts,
            "global_status": global_status,
            "posture_trend": trend_map,
        }

    def to_schema(self, result: dict) -> EnterprisePostureMap:
        return EnterprisePostureMap(
            map_id=f"EIM-POST-{uuid.uuid4().hex[:8]}",
            total_regions=result["total_regions"],
            regions_by_status=result["regions_by_status"],
            global_status=result["global_status"],
            posture_trend=result["posture_trend"],
        )
