"""executive/worldwide/cost_efficiency — analyzes regional cost efficiency"""

from __future__ import annotations

import uuid

from executive.worldwide.schemas import RegionalCostEfficiency


class RegionalCostEfficiencyAnalyzer:
    """Analyzes cost efficiency per region with optimization recommendations."""

    def analyze(
        self,
        region_id: str,
        monthly_cost: float,
        request_count: int,
        waste_pct: float = 0.0,
    ) -> RegionalCostEfficiency:
        if request_count > 0:
            cost_per_request = monthly_cost / request_count
        else:
            cost_per_request = 0.0

        # Efficiency score: lower waste and reasonable cost per request = higher score
        if waste_pct > 0 and cost_per_request > 0:
            efficiency_score = max(0.0, 100.0 - (waste_pct * 0.5) - min(50.0, cost_per_request * 100))
        else:
            efficiency_score = max(0.0, 100.0 - waste_pct)

        # Generate optimization recommendations
        recommendations: list[str] = []
        if waste_pct > 20:
            recommendations.append(f"Reduce resource waste of {waste_pct:.1f}% through rightsizing")
        if cost_per_request > 0.05:
            recommendations.append(f"Cost per request (${cost_per_request:.4f}) is high - consider batching or caching")
        if monthly_cost > 10000:
            recommendations.append("Review reserved instances and commitment discounts")
        if waste_pct <= 5 and cost_per_request < 0.01:
            recommendations.append("Cost profile is optimal - maintain current practices")

        if efficiency_score >= 90:
            trend = "improving"
        elif efficiency_score >= 60:
            trend = "stable"
        else:
            trend = "worsening"

        return RegionalCostEfficiency(
            efficiency_id=f"efficiency-{uuid.uuid4().hex[:8]}",
            region_id=region_id,
            monthly_cost=round(monthly_cost, 2),
            cost_per_request=round(cost_per_request, 6),
            efficiency_score=round(efficiency_score, 2),
            waste_pct=round(waste_pct, 2),
            optimization_recommendations=recommendations,
            trend=trend,
        )

    def compare(self, analyses: list[RegionalCostEfficiency]) -> dict:
        if not analyses:
            return {"best": None, "worst": None, "count": 0}

        best = max(analyses, key=lambda a: a.efficiency_score)
        worst = min(analyses, key=lambda a: a.efficiency_score)

        return {
            "best": best,
            "worst": worst,
            "count": len(analyses),
        }

    def average_efficiency(self, analyses: list[RegionalCostEfficiency]) -> float:
        if not analyses:
            return 0.0
        return sum(a.efficiency_score for a in analyses) / len(analyses)
