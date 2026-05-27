"""risk/civilization/collapse_predictor — civilization collapse risk prediction from leading indicators"""

from __future__ import annotations

import uuid

from risk.civilization.schemas import CivilizationCollapsePrediction

PREFIX = "RCV"


class CivilizationCollapsePredictor:
    """Analyzes leading indicators to predict civilization collapse risk."""

    def predict(self, data: dict | None = None) -> dict:
        data = data or {}

        indicators = data.get("indicators", {})
        cascades = data.get("cascades", [])
        timeline_override = data.get("timeline_override_days", 0)

        # Build leading indicators list from dict keys with high values
        leading: list[str] = []
        total_severity = 0.0
        for name, value in indicators.items():
            if isinstance(value, (int, float)) and value > 30.0:
                leading.append(name)
            total_severity += min(100.0, float(value) if isinstance(value, (int, float)) else 0.0)

        num_indicators = max(len(indicators), 1)
        avg_severity = total_severity / num_indicators

        # Cascade triggers from cascades list
        triggers: list[str] = []
        if isinstance(cascades, list):
            triggers = [str(c) for c in cascades if c]

        # Collapse probability: weighted combination
        base_prob = avg_severity * 0.6
        cascade_boost = min(40.0, len(triggers) * 10.0)
        collapse_probability = min(100.0, round(base_prob + cascade_boost, 2))

        # Estimated timeline
        if timeline_override > 0:
            estimated_days = timeline_override
        elif collapse_probability > 70:
            estimated_days = 30
        elif collapse_probability > 40:
            estimated_days = 180
        else:
            estimated_days = 365

        # Mitigation window open if probability < 80
        mitigation_open = collapse_probability < 80.0

        severity_index = collapse_probability

        return {
            "collapse_probability": collapse_probability,
            "leading_indicators": leading,
            "cascade_triggers": triggers,
            "estimated_timeline_days": estimated_days,
            "mitigation_window_open": mitigation_open,
            "severity_index": severity_index,
        }

    def to_schema(self, result: dict) -> CivilizationCollapsePrediction:
        return CivilizationCollapsePrediction(
            prediction_id=f"{PREFIX}-CLP-{uuid.uuid4().hex[:8]}",
            collapse_probability=result["collapse_probability"],
            leading_indicators=result["leading_indicators"],
            cascade_triggers=result["cascade_triggers"],
            estimated_timeline_days=result["estimated_timeline_days"],
            mitigation_window_open=result["mitigation_window_open"],
            severity_index=result["severity_index"],
        )
