"""evaluation/drift/anomaly — Z-score and IQR anomaly scoring"""

from __future__ import annotations

import math

from evaluation.drift.schemas import AnomalyScore


class AnomalyScorer:
    """Statistical anomaly detection using Z-score and IQR methods."""

    @staticmethod
    def _mean(values: list[float]) -> float:
        if not values:
            return 0.0
        return sum(values) / len(values)

    @staticmethod
    def _std(values: list[float], mean: float | None = None) -> float:
        if len(values) < 2:
            return 0.0
        m = mean if mean is not None else AnomalyScorer._mean(values)
        variance = sum((x - m) ** 2 for x in values) / (len(values) - 1)
        return math.sqrt(variance)

    @staticmethod
    def _percentile(values: list[float], pct: float) -> float:
        if not values:
            return 0.0
        sorted_vals = sorted(values)
        k = (len(sorted_vals) - 1) * pct
        f = int(k)
        c = k - f
        if f + 1 < len(sorted_vals):
            return sorted_vals[f] + c * (sorted_vals[f + 1] - sorted_vals[f])
        return sorted_vals[f]

    @classmethod
    def z_score(cls, values: list[float], value: float) -> float:
        """Compute Z-score of a value relative to a population."""
        if len(values) < 2:
            return 0.0
        mean = cls._mean(values)
        std = cls._std(values, mean)
        if std == 0.0:
            return 0.0
        return (value - mean) / std

    @classmethod
    def iqr_outlier(cls, values: list[float], value: float, multiplier: float = 1.5) -> bool:
        """Check if a value is an IQR outlier."""
        if len(values) < 4:
            return False
        q1 = cls._percentile(values, 0.25)
        q3 = cls._percentile(values, 0.75)
        iqr = q3 - q1
        if iqr == 0.0:
            return False
        lower = q1 - multiplier * iqr
        upper = q3 + multiplier * iqr
        return value < lower or value > upper

    @classmethod
    def combined_score(cls, values: list[float], value: float) -> AnomalyScore:
        """Produce a combined anomaly score using both Z-score and IQR."""
        z = cls.z_score(values, value)
        iqr_outlier = cls.iqr_outlier(values, value)
        is_anomaly = abs(z) > 3.0 or iqr_outlier
        return AnomalyScore(
            z_score=round(z, 4),
            iqr_score=1.0 if iqr_outlier else 0.0,
            is_anomaly=is_anomaly,
            method="combined",
        )
