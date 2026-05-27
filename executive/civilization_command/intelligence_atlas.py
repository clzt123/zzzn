"""Sovereign Intelligence Atlas Builder — maps intelligence nodes and density."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from executive.civilization_command.schemas import SovereignIntelligenceAtlas


class SovereignIntelligenceAtlasBuilder:
    """Builds a sovereign intelligence atlas from provided node and region data."""

    def build(self, data: dict[str, Any]) -> dict[str, Any]:
        """Build intelligence atlas metrics from data.

        Args:
            data: Dict with optional keys: atlas_id, mapped_regions,
                  total_intelligence_nodes, unmapped_zones.

        Returns:
            Dict with computed atlas metrics.
        """
        atlas_id = data.get("atlas_id", "SIA-0001")
        mapped_regions = int(data.get("mapped_regions", 0))
        total_intelligence_nodes = int(data.get("total_intelligence_nodes", 0))
        unmapped_zones = list(data.get("unmapped_zones", []))

        if mapped_regions > 0:
            intelligence_density = total_intelligence_nodes / mapped_regions
            atlas_completeness_pct = min(
                100.0, (mapped_regions / max(mapped_regions + len(unmapped_zones), 1)) * 100.0
            )
        else:
            intelligence_density = 0.0
            atlas_completeness_pct = 0.0

        return {
            "atlas_id": atlas_id,
            "mapped_regions": mapped_regions,
            "total_intelligence_nodes": total_intelligence_nodes,
            "intelligence_density": round(intelligence_density, 4),
            "atlas_completeness_pct": round(atlas_completeness_pct, 2),
            "unmapped_zones": unmapped_zones,
            "generated_at": datetime.utcnow(),
        }

    def to_schema(self, data: dict[str, Any]) -> SovereignIntelligenceAtlas:
        """Convert build result dict to a SovereignIntelligenceAtlas schema."""
        result = self.build(data)
        return SovereignIntelligenceAtlas(**result)
