"""Civilization Coherence Heatmap Builder — maps coherence and fragmentation zones."""

from __future__ import annotations

from typing import Any

from executive.meta_command.schemas import CivilizationCoherenceHeatmap


class CivilizationCoherenceHeatmapBuilder:
    """Builds a heatmap of civilization coherence across meta-regions."""

    def build(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Build coherence heatmap data and return computed metrics.

        Args:
            data: Dict with optional keys: heatmap_id, high_coherence_zones,
                  low_coherence_zones, critical_fragmentation_zones, heatmap_resolution.

        Returns:
            Dict with computed heatmap metrics.
        """
        if data is None:
            data = {}

        heatmap_id = data.get("heatmap_id", None)
        high_coherence_zones: list[str] = list(data.get("high_coherence_zones", []))
        low_coherence_zones: list[str] = list(data.get("low_coherence_zones", []))
        critical_fragmentation_zones: list[str] = list(
            data.get("critical_fragmentation_zones", [])
        )
        heatmap_resolution = float(data.get("heatmap_resolution", 0.0))

        # Auto-compute resolution from total zone count
        total_zones = (
            len(high_coherence_zones)
            + len(low_coherence_zones)
            + len(critical_fragmentation_zones)
        )
        if total_zones > 0:
            heatmap_resolution = round(total_zones * 5.0, 2)

        return {
            "heatmap_id": heatmap_id or "EMC-CHM-0001",
            "high_coherence_zones": high_coherence_zones,
            "low_coherence_zones": low_coherence_zones,
            "critical_fragmentation_zones": critical_fragmentation_zones,
            "heatmap_resolution": heatmap_resolution,
        }

    def to_schema(
        self, data: dict[str, Any] | None = None
    ) -> CivilizationCoherenceHeatmap:
        """Convert build result dict to a CivilizationCoherenceHeatmap schema.

        Args:
            data: Raw build data.

        Returns:
            CivilizationCoherenceHeatmap instance.
        """
        result = self.build(data)
        return CivilizationCoherenceHeatmap(**result)
