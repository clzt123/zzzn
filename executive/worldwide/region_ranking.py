"""executive/worldwide/region_ranking — ranks region health worldwide"""

from __future__ import annotations

import uuid

from executive.worldwide.schemas import RegionHealthRanking


class RegionHealthRanker:
    """Ranks regions by health score, uptime, and incident count."""

    def __init__(self) -> None:
        self._rankings: list[RegionHealthRanking] = []

    def rank(
        self,
        region_scores: dict[str, float],
        uptimes: dict[str, float] | None = None,
        incidents: dict[str, int] | None = None,
    ) -> list[RegionHealthRanking]:
        uptimes = uptimes or {}
        incidents = incidents or {}

        if not region_scores:
            self._rankings = []
            return []

        sorted_regions = sorted(region_scores.items(), key=lambda x: x[1], reverse=True)

        rankings: list[RegionHealthRanking] = []
        for rank_idx, (region_id, score) in enumerate(sorted_regions, start=1):
            uptime_val = uptimes.get(region_id, 100.0)
            incident_val = incidents.get(region_id, 0)

            if score >= 90:
                status = "excellent"
            elif score >= 75:
                status = "good"
            elif score >= 50:
                status = "fair"
            else:
                status = "poor"

            if incident_val > 0:
                trend = "down"
            elif score >= 80:
                trend = "up"
            else:
                trend = "flat"

            rankings.append(RegionHealthRanking(
                ranking_id=f"ranking-{uuid.uuid4().hex[:8]}",
                region_id=region_id,
                rank=rank_idx,
                health_score=round(score, 2),
                uptime_pct=round(uptime_val, 2),
                incident_count=incident_val,
                status=status,
                trend=trend,
            ))

        self._rankings = rankings
        return rankings

    def top(self, n: int = 3) -> list[RegionHealthRanking]:
        if not self._rankings:
            return []
        return sorted(self._rankings, key=lambda r: r.health_score, reverse=True)[:n]

    def bottom(self, n: int = 3) -> list[RegionHealthRanking]:
        if not self._rankings:
            return []
        return sorted(self._rankings, key=lambda r: r.health_score)[:n]

    def best_region(self) -> RegionHealthRanking | None:
        top_list = self.top(1)
        return top_list[0] if top_list else None

    def worst_region(self) -> RegionHealthRanking | None:
        bottom_list = self.bottom(1)
        return bottom_list[0] if bottom_list else None
