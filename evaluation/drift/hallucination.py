"""evaluation/drift/hallucination — hallucination rate acceleration detection"""

from __future__ import annotations

from evaluation.drift.schemas import HallucinationDriftResult
from evaluation.baselines.diff import _linear_regression_slope


class HallucinationDriftDetector:
    """Detects acceleration in hallucination rate over time."""

    def __init__(self, acceleration_threshold: float = 0.01):
        self.acceleration_threshold = acceleration_threshold

    @staticmethod
    def _compute_roc(values: list[float]) -> list[float]:
        """Compute rate of change between consecutive values."""
        if len(values) < 2:
            return []
        return [values[i + 1] - values[i] for i in range(len(values) - 1)]

    def detect(self, time_series: list[float], labels: list[str]) -> HallucinationDriftResult:
        """Detect acceleration in hallucination rate time series."""
        if len(time_series) < 3:
            return HallucinationDriftResult()

        roc = self._compute_roc(time_series)
        slope = _linear_regression_slope(time_series)

        acceleration_points: list[dict] = []
        for i in range(1, len(roc)):
            accel = roc[i] - roc[i - 1]
            if accel > self.acceleration_threshold:
                acceleration_points.append({
                    "index": i + 1,
                    "label": labels[i + 1] if i + 1 < len(labels) else f"point_{i + 1}",
                    "acceleration": round(accel, 4),
                })

        drift_detected = len(acceleration_points) > 0
        threshold_breach = any(abs(a["acceleration"]) > self.acceleration_threshold * 3 for a in acceleration_points)

        return HallucinationDriftResult(
            current_slope=round(slope, 6),
            acceleration_points=acceleration_points,
            drift_detected=drift_detected,
            rate_of_change=round(roc[-1] if roc else 0.0, 4),
            threshold_breach=threshold_breach,
        )
