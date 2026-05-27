"""Ecosystem Entropy Heatmap Builder — maps entropy levels across ecosystems."""

from __future__ import annotations

from typing import Any

from executive.civilization_command.schemas import EcosystemEntropyHeatmap


class EcosystemEntropyHeatmapBuilder:
    """Builds an entropy heatmap from ecosystem entropy data."""

    def build(self, data: dict[str, Any]) -> dict[str, Any]:
        """Build entropy heatmap metrics.

        Args:
            data: Dict with optional keys: heatmap_id, monitored_ecosystems,
                  entropy_levels, high_entropy_zones, entropy_trend.

        Returns:
            Dict with computed entropy metrics.
        """
        heatmap_id = data.get("heatmap_id", "EEH-0001")
        monitored_ecosystems = int(data.get("monitored_ecosystems", 0))
        entropy_levels = dict(data.get("entropy_levels", {}))
        high_entropy_zones = list(data.get("high_entropy_zones", []))
        entropy_trend = str(data.get("entropy_trend", "STABLE"))

        if entropy_levels:
            heatmap_score = round(
                sum(entropy_levels.values()) / len(entropy_levels), 2
            )
        else:
            heatmap_score = 0.0

        if monitored_ecosystems == 0:
            monitored_ecosystems = len(entropy_levels)

        return {
            "heatmap_id": heatmap_id,
            "monitored_ecosystems": monitored_ecosystems,
            "entropy_levels": entropy_levels,
            "high_entropy_zones": high_entropy_zones,
            "entropy_trend": entropy_trend,
            "heatmap_score": heatmap_score,
        }

    def to_schema(self, data: dict[str, Any]) -> EcosystemEntropyHeatmap:
        """Convert build result dict to an EcosystemEntropyHeatmap schema."""
        result = self.build(data)
        return EcosystemEntropyHeatmap(**result)
