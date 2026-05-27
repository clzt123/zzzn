"""risk/existential/collapse_predictor — supra-intelligence collapse prediction engine"""

from __future__ import annotations

import hashlib
import uuid
from typing import Any

from risk.existential.schemas import SupraIntelligenceCollapsePrediction

PREFIX = "REX"


class SupraIntelligenceCollapsePredictionEngine:
    """Predicts supra-intelligence infrastructure collapse from leading indicators."""

    def predict(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}

        indicators = data.get("indicators", [])
        base_probability = float(data.get("base_probability", 0.0))
        signal_count = int(data.get("signal_count", 0))
        timeline_override = data.get("timeline_override_months")

        # Process collapse indicators
        collapse_indicators: list[str] = []
        if isinstance(indicators, list):
            collapse_indicators = [str(i) for i in indicators if i]

        # Collapse probability: base + weighted indicator count
        indicator_weight = len(collapse_indicators) * 6.0
        collapse_probability = min(100.0, round(base_probability + indicator_weight, 2))

        # Early warning signals count
        early_warning_signals = max(signal_count, len(collapse_indicators))

        # Collapse timeline: shorter for higher probability
        if timeline_override is not None:
            collapse_timeline_months = float(timeline_override)
        elif collapse_probability > 70:
            collapse_timeline_months = 3.0
        elif collapse_probability > 40:
            collapse_timeline_months = 12.0
        else:
            collapse_timeline_months = 36.0

        # Hash indicators
        indicator_hash_input = "|".join(sorted(collapse_indicators))
        _ = hashlib.sha256(indicator_hash_input.encode()).hexdigest()

        return {
            "collapse_indicators": collapse_indicators,
            "collapse_probability": collapse_probability,
            "collapse_timeline_months": collapse_timeline_months,
            "early_warning_signals": early_warning_signals,
        }

    def to_schema(self, result: dict[str, Any]) -> SupraIntelligenceCollapsePrediction:
        return SupraIntelligenceCollapsePrediction(
            collapse_id=f"{PREFIX}-CLP-{uuid.uuid4().hex[:8]}",
            collapse_indicators=result["collapse_indicators"],
            collapse_probability=result["collapse_probability"],
            collapse_timeline_months=result["collapse_timeline_months"],
            early_warning_signals=result["early_warning_signals"],
        )
