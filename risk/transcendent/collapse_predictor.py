"""risk/transcendent/collapse_predictor — transcendent collapse prediction engine"""

from __future__ import annotations

import uuid
from typing import Any

from risk.transcendent.schemas import TranscendentCollapsePrediction

PREFIX = "RTX"


class TranscendentCollapsePredictionEngine:
    """Predicts transcendent civilization-tier collapse from indicator data."""

    def predict(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}

        indicators_input = data.get("indicators", [])
        base_probability = float(data.get("base_probability", 0.0))

        collapse_indicators: list[str] = []
        if isinstance(indicators_input, list):
            collapse_indicators = [str(s) for s in indicators_input if s]

        # Collapse probability scales with indicators count and severity
        indicator_weight = min(5.0, len(collapse_indicators) * 1.8)
        collapse_probability = round(min(100.0, max(0.0, base_probability + indicator_weight)), 2)

        # Horizon shortens as probability increases
        if collapse_probability > 80.0:
            collapse_horizon_years = round(max(1.0, 100.0 * (1.0 - collapse_probability / 100.0)), 1)
        elif collapse_probability > 50.0:
            collapse_horizon_years = round(max(5.0, 100.0 * (1.0 - collapse_probability / 200.0)), 1)
        else:
            collapse_horizon_years = round(100.0 - collapse_probability * 0.5, 1)

        # Early warning count based on indicator diversity
        early_warning_count = min(len(collapse_indicators) * 2, 20)

        return {
            "collapse_indicators": collapse_indicators,
            "collapse_probability": collapse_probability,
            "collapse_horizon_years": collapse_horizon_years,
            "early_warning_count": early_warning_count,
        }

    def to_schema(self, result: dict[str, Any]) -> TranscendentCollapsePrediction:
        return TranscendentCollapsePrediction(
            collapse_id=f"{PREFIX}-CLP-{uuid.uuid4().hex[:8]}",
            collapse_indicators=result["collapse_indicators"],
            collapse_probability=result["collapse_probability"],
            collapse_horizon_years=result["collapse_horizon_years"],
            early_warning_count=result["early_warning_count"],
        )
