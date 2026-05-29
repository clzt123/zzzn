"""evaluation/baselines/diff.py — drift analysis with linear regression and acceleration detection"""
from __future__ import annotations

import math

from evaluation.baselines.schemas import (
    BaselineSnapshot,
    DriftMetric,
    DriftReport,
    TrendDirection,
)


def compute_drift(snapshots: list[BaselineSnapshot]) -> DriftReport:
    """Compute drift analysis across an ordered list of snapshots.

    Args:
        snapshots: List of snapshots ordered oldest to newest.

    Returns:
        DriftReport with per-metric drift analysis.
    """
    if len(snapshots) < 2:
        return DriftReport(span_count=len(snapshots))

    metric_names = [
        "pass_rate",
        "aggregate_hallucination_score",
        "aggregate_citation_score",
        "calibration_ece",
    ]

    labels = [s.metadata.snapshot_id for s in snapshots]

    metrics: dict[str, DriftMetric] = {}
    trends: dict[str, TrendDirection] = {}
    acceleration_points: list[dict] = []

    for name in metric_names:
        values = [_extract_metric(s, name) for s in snapshots]
        drift_metric = _compute_drift_metric(name, values, labels)
        metrics[name] = drift_metric
        trends[name] = _classify_trend(drift_metric)

        accel = _detect_acceleration(name, values, labels)
        acceleration_points.extend(accel)

    baseline_range = (labels[0], labels[-1])
    summary = _build_summary(metrics, trends, len(snapshots))

    return DriftReport(
        baseline_range=baseline_range,
        span_count=len(snapshots),
        metrics=metrics,
        trends=trends,
        acceleration_points=acceleration_points,
        summary=summary,
    )


def _extract_metric(snapshot: BaselineSnapshot, name: str) -> float:
    """Extract a metric value from a snapshot by name."""
    mapping = {
        "pass_rate": snapshot.pass_rate,
        "aggregate_hallucination_score": snapshot.aggregate_hallucination_score,
        "aggregate_citation_score": snapshot.aggregate_citation_score,
        "calibration_ece": snapshot.calibration_ece,
    }
    return mapping.get(name, 0.0)


def _compute_drift_metric(
    name: str, values: list[float], labels: list[str]
) -> DriftMetric:
    """Compute a DriftMetric with slope, mean, std_dev."""
    n = len(values)
    mean = sum(values) / n if n > 0 else 0.0

    variance = sum((v - mean) ** 2 for v in values) / n if n > 1 else 0.0
    std_dev = math.sqrt(variance)

    slope = _linear_regression_slope(values)

    return DriftMetric(
        metric_name=name,
        values=values,
        labels=labels,
        mean=mean,
        std_dev=std_dev,
        slope=slope,
    )


def _linear_regression_slope(values: list[float]) -> float:
    """Compute linear regression slope (least squares)."""
    n = len(values)
    if n < 2:
        return 0.0

    x_mean = (n - 1) / 2.0
    y_mean = sum(values) / n

    numerator = sum((i - x_mean) * (values[i] - y_mean) for i in range(n))
    denominator = sum((i - x_mean) ** 2 for i in range(n))

    if denominator == 0:
        return 0.0
    return numerator / denominator


def _classify_trend(metric: DriftMetric) -> TrendDirection:
    """Classify trend direction from slope and magnitude."""
    if len(metric.values) < 2:
        return TrendDirection.STABLE

    slope = metric.slope
    recent_range = abs(metric.values[-1] - metric.values[-2]) if len(metric.values) >= 2 else 0.0

    threshold = 0.001
    if abs(slope) <= threshold and recent_range <= threshold:
        return TrendDirection.STABLE

    # For hallucination and calibration_ece, negative slope is good
    if metric.metric_name in ("aggregate_hallucination_score", "calibration_ece"):
        if slope < -threshold:
            return TrendDirection.IMPROVING
        elif slope > threshold:
            return TrendDirection.DEGRADING
    else:
        # For pass_rate and citation_score, positive slope is good
        if slope > threshold:
            return TrendDirection.IMPROVING
        elif slope < -threshold:
            return TrendDirection.DEGRADING

    return TrendDirection.STABLE


def _detect_acceleration(
    name: str, values: list[float], labels: list[str]
) -> list[dict]:
    """Detect acceleration points where the rate of change increases."""
    if len(values) < 3:
        return []

    points: list[dict] = []
    for i in range(2, len(values)):
        delta_prev = abs(values[i - 1] - values[i - 2])
        delta_curr = abs(values[i] - values[i - 1])

        if delta_prev > 0 and delta_curr > delta_prev * 2.0:
            points.append({
                "metric": name,
                "snapshot_id": labels[i],
                "index": i,
                "value": values[i],
                "previous_delta": delta_prev,
                "current_delta": delta_curr,
                "acceleration_factor": delta_curr / delta_prev if delta_prev > 0 else 0,
            })

    return points


def _build_summary(
    metrics: dict[str, DriftMetric],
    trends: dict[str, TrendDirection],
    span: int,
) -> str:
    """Build a human-readable summary of drift analysis."""
    trend_labels = {
        TrendDirection.IMPROVING: "improving",
        TrendDirection.STABLE: "stable",
        TrendDirection.DEGRADING: "degrading",
    }

    parts = [f"Analysis across {span} snapshots:"]
    for name, trend in trends.items():
        short_name = name.replace("aggregate_", "")
        direction = trend_labels.get(trend, "unknown")
        metric = metrics.get(name)
        slope_str = f"{metric.slope:+.4f}" if metric else "N/A"
        parts.append(f"  {short_name}: {direction} (slope={slope_str})")

    return "\n".join(parts)
