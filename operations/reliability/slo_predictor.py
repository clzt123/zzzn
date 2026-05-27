"""operations/reliability/slo_predictor — SLO breach prediction via linear regression"""

from __future__ import annotations

from evaluation.baselines.diff import _linear_regression_slope
from operations.reliability.schemas import SLOBreachPrediction


class SLOBreachPredictor:
    """Predicts SLO breaches using linear regression projection.

    Projects the metric value 7 days forward based on the historical trend slope.
    Breach probability is estimated from how close the projected value is to the threshold.
    """

    def predict(
        self,
        slo_name: str,
        historical_values: list[float],
        slo_threshold: float,
        higher_is_better: bool = True,
    ) -> SLOBreachPrediction:
        if len(historical_values) < 2:
            return SLOBreachPrediction(
                slo_name=slo_name,
                current_value=historical_values[0] if historical_values else 0.0,
                predicted_value_7d=historical_values[0] if historical_values else 0.0,
                breach_probability=0.0,
                slope=0.0,
            )

        slope = _linear_regression_slope(historical_values)
        current_value = historical_values[-1]
        # Project 7 days forward (assuming each data point is one day)
        predicted_7d = current_value + slope * 7

        # Calculate breach probability based on distance from threshold
        if higher_is_better:
            # Metric should stay above threshold (e.g., accuracy, health score)
            margin = predicted_7d - slo_threshold
            if margin <= 0:
                breach_probability = 1.0
            elif margin > 0:
                # Normalize: margin of 10+ units → near 0, margin of 0 → near 1.0
                breach_probability = max(0.0, 1.0 - margin / max(abs(slo_threshold), 0.001))
        else:
            # Metric should stay below threshold (e.g., error rate, latency)
            margin = slo_threshold - predicted_7d
            if margin <= 0:
                breach_probability = 1.0
            elif margin > 0:
                breach_probability = max(0.0, 1.0 - margin / max(abs(slo_threshold), 0.001))

        breach_probability = min(1.0, breach_probability)

        return SLOBreachPrediction(
            slo_name=slo_name,
            current_value=round(current_value, 4),
            predicted_value_7d=round(predicted_7d, 4),
            breach_probability=round(breach_probability, 4),
            slope=round(slope, 6),
        )
