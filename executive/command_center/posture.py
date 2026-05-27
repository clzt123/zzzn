"""executive/command_center/posture — synthesizes live posture from all sources"""

from __future__ import annotations

import uuid

from executive.command_center.schemas import LivePlatformPosture


class PostureAggregator:
    """Aggregates platform posture from multiple operational sources."""

    def assess(
        self,
        active_incidents: int = 0,
        services_healthy: int = 0,
        services_degraded: int = 0,
        services_down: int = 0,
    ) -> LivePlatformPosture:
        if services_down > 0 or active_incidents > 5:
            status = "critical"
        elif services_degraded > 0 or active_incidents > 0:
            status = "degraded"
        elif services_healthy > 0:
            status = "healthy"
        else:
            status = "unknown"

        return LivePlatformPosture(
            posture_id=f"posture-{uuid.uuid4().hex[:8]}",
            overall_status=status,
            active_incidents=active_incidents,
            services_healthy=services_healthy,
            services_degraded=services_degraded,
            services_down=services_down,
        )

    def is_critical(self, posture: LivePlatformPosture) -> bool:
        return posture.overall_status == "critical"
