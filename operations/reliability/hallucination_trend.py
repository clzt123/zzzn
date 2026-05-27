"""operations/reliability/hallucination_trend — hallucination rate trending analysis"""

from __future__ import annotations

from evaluation.baselines.diff import _linear_regression_slope
from operations.reliability.schemas import HallucinationTrendMetrics


class HallucinationTrendAnalyzer:
    """Analyzes hallucination score trends over time."""

    def analyze(self, scores: list[float], labels: list[str]) -> HallucinationTrendMetrics:
        if len(scores) < 2:
            return HallucinationTrendMetrics(
                current_rate=scores[0] if scores else 0.0,
                data_points=len(scores),
            )

        slope = _linear_regression_slope(scores)
        current_rate = scores[-1]

        if slope < -0.001:
            trend = "improving"
        elif slope > 0.001:
            trend = "degrading"
        else:
            trend = "stable"

        return HallucinationTrendMetrics(
            current_rate=round(current_rate, 4),
            slope=round(slope, 6),
            trend_direction=trend,
            data_points=len(scores),
        )
