"""executive/sovereign_command/governance_heatmap.py — global governance heatmap analyzer"""

from __future__ import annotations

import uuid

from executive.sovereign_command.schemas import GlobalGovernanceHeatmap


class GlobalGovernanceHeatmapAnalyzer:
    """Produces worldwide governance heatmap showing compliance and risk distribution."""

    def analyze(self, data: dict | None = None) -> dict:
        data = data or {}
        regions = data.get("regions", [])

        high = sum(1 for r in regions if r.get("compliance", 0) >= 80)
        medium = sum(1 for r in regions if 50 <= r.get("compliance", 0) < 80)
        low = sum(1 for r in regions if r.get("compliance", 0) < 50)
        hotspots = [r.get("code", "") for r in regions if r.get("compliance", 0) < 30]

        total = len(regions)
        score = 100.0 if total == 0 else (high * 100 + medium * 60 + low * 20) / total

        return {
            "total_regions": total,
            "high_compliance_regions": high,
            "medium_compliance_regions": medium,
            "low_compliance_regions": low,
            "critical_hotspots": hotspots,
            "heatmap_score": round(score, 2),
        }

    def to_schema(self, result: dict) -> GlobalGovernanceHeatmap:
        return GlobalGovernanceHeatmap(
            heatmap_id=f"ESC-GGH-{uuid.uuid4().hex[:8]}",
            total_regions=result.get("total_regions", 0),
            high_compliance_regions=result.get("high_compliance_regions", 0),
            medium_compliance_regions=result.get("medium_compliance_regions", 0),
            low_compliance_regions=result.get("low_compliance_regions", 0),
            critical_hotspots=result.get("critical_hotspots", []),
            heatmap_score=result.get("heatmap_score", 100.0),
        )
