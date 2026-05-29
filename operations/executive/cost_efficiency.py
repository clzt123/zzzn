"""executive/cost_efficiency â?cost efficiency analysis (tokens per successful analysis)"""

from __future__ import annotations

from evaluation.baselines.diff import _linear_regression_slope
from operations.executive.schemas import CostEfficiencyTrend


class CostEfficiencyAnalyzer:
    """Analyzes cost efficiency trends for executive reporting."""

    def analyze(
        self,
        period: str,
        total_tokens: int,
        total_cost_usd: float,
        successful_analyses: int,
        historical_cost_per_analysis: list[float] | None = None,
    ) -> CostEfficiencyTrend:
        if successful_analyses > 0:
            cost_per = total_cost_usd / successful_analyses
        else:
            cost_per = 0.0

        trend = "stable"
        if historical_cost_per_analysis and len(historical_cost_per_analysis) >= 2:
            slope = _linear_regression_slope(historical_cost_per_analysis)
            if slope < -0.001:
                trend = "improving"
            elif slope > 0.001:
                trend = "degrading"

        return CostEfficiencyTrend(
            period=period,
            total_tokens=total_tokens,
            total_cost_usd=round(total_cost_usd, 2),
            successful_analyses=successful_analyses,
            cost_per_successful_analysis=round(cost_per, 4),
            trend=trend,
        )
