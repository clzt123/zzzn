"""evaluation/drift/seasonal — seasonal baseline modeling with hour-of-day and day-of-week patterns"""

from __future__ import annotations

from evaluation.drift.schemas import AnomalyScore, SeasonalBaseline
from evaluation.drift.anomaly import AnomalyScorer


class SeasonalBaselineModeler:
    """Builds and compares seasonal baselines for time-of-day and day-of-week patterns."""

    @staticmethod
    def build_model(historical: list[dict]) -> SeasonalBaseline:
        """Build a seasonal baseline from historical data points.

        Each item in historical should have: hour (0-23), day_of_week (0=Mon-6=Sun), value (float).
        """
        hour_values: dict[int, list[float]] = {}
        dow_values: dict[int, list[float]] = {}

        for entry in historical:
            hour = entry.get("hour", 0)
            dow = entry.get("day_of_week", 0)
            value = entry.get("value", 0.0)

            hour_values.setdefault(hour, []).append(value)
            dow_values.setdefault(dow, []).append(value)

        hour_means = {h: sum(v) / len(v) for h, v in hour_values.items()}
        dow_means = {d: sum(v) / len(v) for d, v in dow_values.items()}

        return SeasonalBaseline(
            model_name="seasonal_baseline",
            hour_of_day_means=hour_means,
            day_of_week_means=dow_means,
            training_points=len(historical),
        )

    @staticmethod
    def compare(current: dict, baseline: SeasonalBaseline) -> AnomalyScore:
        """Compare current observation against a seasonal baseline.

        current should have: hour (0-23), day_of_week (0=Mon-6=Sun), value (float).
        """
        hour = current.get("hour", 0)
        dow = current.get("day_of_week", 0)
        value = current.get("value", 0.0)

        expected_hour = baseline.hour_of_day_means.get(hour)
        expected_dow = baseline.day_of_week_means.get(dow)

        deviations: list[float] = []
        if expected_hour is not None and expected_hour != 0:
            deviations.append(abs(value - expected_hour) / expected_hour)
        if expected_dow is not None and expected_dow != 0:
            deviations.append(abs(value - expected_dow) / expected_dow)

        if not deviations:
            return AnomalyScore()

        avg_deviation = sum(deviations) / len(deviations)

        # Use all baseline hour means for Z-score context
        all_means = list(baseline.hour_of_day_means.values()) + list(baseline.day_of_week_means.values())
        return AnomalyScorer.combined_score(all_means, value)
