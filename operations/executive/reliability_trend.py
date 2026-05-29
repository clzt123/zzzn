"""executive/reliability_trend â?reliability trend time-series analysis"""

from __future__ import annotations

from evaluation.baselines.diff import _linear_regression_slope
from operations.executive.schemas import ReliabilityTrend


class ReliabilityTrendGenerator:
    """Generates reliability trend data for executive reporting."""

    def generate(
        self,
        metric_name: str,
        values: list[float],
        timestamps: list[str] | None = None,
    ) -> ReliabilityTrend:
        if len(values) < 2:
            return ReliabilityTrend(
                metric_name=metric_name,
                values=values,
                timestamps=timestamps or [],
                trend="stable",
                current_value=values[0] if values else 0.0,
                change_pct=0.0,
            )

        slope = _linear_regression_slope(values)
        current_value = values[-1]

        if slope < -0.001:
            trend = "improving"
        elif slope > 0.001:
            trend = "degrading"
        else:
            trend = "stable"

        if values[-2] != 0:
            change_pct = ((values[-1] - values[-2]) / abs(values[-2])) * 100.0
        else:
            change_pct = 0.0

        return ReliabilityTrend(
            metric_name=metric_name,
            values=values,
            timestamps=timestamps or [],
            trend=trend,
            current_value=round(current_value, 4),
            change_pct=round(change_pct, 2),
        )
