"""executive/command_center/heatmap — reliability heatmap generator"""

from __future__ import annotations

import uuid

from executive.command_center.schemas import ReliabilityHeatmap


class HeatmapGenerator:
    """Generates reliability heatmaps from service scores."""

    def generate(
        self,
        services: dict[str, float] | None = None,
        zones: list[str] | None = None,
    ) -> ReliabilityHeatmap:
        services = services or {}
        zones = zones or []
        scores = list(services.values())

        return ReliabilityHeatmap(
            heatmap_id=f"heatmap-{uuid.uuid4().hex[:8]}",
            services=services,
            zones=zones,
            scores=scores,
        )

    def average_score(self, heatmap: ReliabilityHeatmap) -> float:
        if not heatmap.scores:
            return 0.0
        return sum(heatmap.scores) / len(heatmap.scores)

    def lowest_service(self, heatmap: ReliabilityHeatmap) -> str | None:
        if not heatmap.services:
            return None
        return min(heatmap.services, key=lambda k: heatmap.services[k])
