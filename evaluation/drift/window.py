"""evaluation/drift/window — rolling window analysis for drift detection"""

from __future__ import annotations

from datetime import datetime

from evaluation.baselines.schemas import DriftMetric
from evaluation.baselines.diff import _linear_regression_slope
from evaluation.drift.schemas import RollingWindowConfig


class RollingWindowAnalyzer:
    """Analyzes time series data using configurable rolling windows."""

    def __init__(self, config: RollingWindowConfig | None = None):
        self.config = config or RollingWindowConfig()

    def compute_windows(
        self, timestamps: list[datetime], values: list[float]
    ) -> list[DriftMetric]:
        """Produce one DriftMetric per rolling window with linear regression slope."""
        if len(timestamps) != len(values) or len(values) < self.config.min_data_points:
            return []

        paired = sorted(zip(timestamps, values), key=lambda x: x[0])
        sorted_timestamps = [p[0] for p in paired]
        sorted_values = [p[1] for p in paired]

        results: list[DriftMetric] = []
        window_seconds = self.config.window_size_hours * 3600
        stride_seconds = self.config.stride_hours * 3600

        if stride_seconds <= 0:
            return []

        start_time = sorted_timestamps[0]
        end_time = sorted_timestamps[-1]

        current_start = start_time
        window_idx = 0

        while current_start < end_time:
            current_end_ts = current_start.timestamp() + window_seconds
            window_values: list[float] = []
            window_labels: list[str] = []

            for ts, val in zip(sorted_timestamps, sorted_values):
                if current_start.timestamp() <= ts.timestamp() < current_end_ts:
                    window_values.append(val)
                    window_labels.append(ts.isoformat())

            if len(window_values) >= self.config.min_data_points:
                slope = _linear_regression_slope(window_values)
                mean_val = sum(window_values) / len(window_values)
                std_val = (
                    (sum((x - mean_val) ** 2 for x in window_values) / (len(window_values) - 1)) ** 0.5
                    if len(window_values) > 1
                    else 0.0
                )
                metric = DriftMetric(
                    metric_name=f"window_{window_idx}",
                    values=window_values,
                    labels=window_labels,
                    mean=round(mean_val, 4),
                    std_dev=round(std_val, 4),
                    slope=round(slope, 6),
                    is_accelerating=False,
                )
                results.append(metric)

            window_idx += 1
            current_start = datetime.fromtimestamp(
                current_start.timestamp() + stride_seconds
            )

        return results
