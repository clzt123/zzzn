"""executive/worldwide/posture — synthesizes global posture from all region statuses"""

from __future__ import annotations

import uuid

from executive.worldwide.schemas import GlobalOperationsPosture


class GlobalPostureAggregator:
    """Aggregates global operations posture from per-region health statuses."""

    def assess(self, region_health: dict[str, str] | None = None) -> GlobalOperationsPosture:
        region_health = region_health or {}

        regions_healthy = 0
        regions_degraded = 0
        regions_critical = 0

        for status in region_health.values():
            if status == "healthy":
                regions_healthy += 1
            elif status == "degraded":
                regions_degraded += 1
            elif status == "critical":
                regions_critical += 1

        total_regions = len(region_health)

        if regions_critical > 0:
            overall_status = "critical"
        elif regions_degraded > 0:
            overall_status = "degraded"
        elif regions_healthy > 0:
            overall_status = "healthy"
        else:
            overall_status = "unknown"

        return GlobalOperationsPosture(
            posture_id=f"global-posture-{uuid.uuid4().hex[:8]}",
            overall_status=overall_status,
            regions_healthy=regions_healthy,
            regions_degraded=regions_degraded,
            regions_critical=regions_critical,
            total_regions=total_regions,
            active_global_incidents=regions_critical + regions_degraded,
        )

    def is_critical(self, posture: GlobalOperationsPosture) -> bool:
        return posture.overall_status == "critical"

    def healthy_ratio(self, posture: GlobalOperationsPosture) -> float:
        if posture.total_regions == 0:
            return 0.0
        return posture.regions_healthy / posture.total_regions
