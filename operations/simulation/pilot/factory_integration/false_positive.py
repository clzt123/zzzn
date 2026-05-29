from __future__ import annotations

from typing import Any

from operations.simulation.pilot.factory_integration.schemas import FalsePositiveRate


class FalsePositiveRateTracker:
    """Tracks false positive rates with trend analysis."""

    def __init__(self) -> None:
        self._trend: list[str] = []

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        if data is None:
            data = {}
        fp = int(data.get("false_positives", data.get("fp", 10)))
        tp = int(data.get("true_positives", data.get("tp", 90)))
        fp = max(0, fp)
        tp = max(0, tp)
        total = fp + tp
        if total > 0:
            fpr = round(fp / total, 4)
        else:
            fpr = 0.0
        fpr = max(0.0, min(1.0, fpr))
        self._trend = list(data.get("rate_trend", data.get("trend", [])))
        threshold = bool(data.get("threshold_adjusted", data.get("threshold", False)))
        return {
            "false_positives": fp,
            "true_positives": tp,
            "false_positive_rate": fpr,
            "rate_trend": self._trend,
            "threshold_adjusted": threshold,
        }

    def to_schema(self, result: dict[str, Any] | None = None) -> FalsePositiveRate:
        if result is None:
            result = {}
        return FalsePositiveRate(
            false_positives=int(result.get("false_positives", 0)),
            true_positives=int(result.get("true_positives", 0)),
            false_positive_rate=round(float(result.get("false_positive_rate", 0.0)), 4),
            rate_trend=list(result.get("rate_trend", [])),
            threshold_adjusted=bool(result.get("threshold_adjusted", False)),
        )
