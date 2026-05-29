"""ConstitutionalDriftPredictor — predicts constitutional drift between versions."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from governance.constitutional.ai.schemas import ConstitutionalDrift


class ConstitutionalDriftPredictor:
    """Predicts drift between two constitutional versions."""

    def predict(self, data: dict[str, Any]) -> dict[str, Any]:
        """Predict constitutional drift between versions.

        Parameters
        ----------
        data : dict
            Expected keys:
            - previous_version (str)
            - current_version (str)
            - previous_alignment_score (float)
            - current_alignment_score (float)

        Returns
        -------
        dict[str, Any]
        """
        previous_version: str = data.get("previous_version", "")
        current_version: str = data.get("current_version", "")
        prev_score: float = float(data.get("previous_alignment_score", 0.0))
        curr_score: float = float(data.get("current_alignment_score", 0.0))

        drift_magnitude: float = round(abs(curr_score - prev_score), 4)

        # Determine drift direction
        if curr_score > prev_score:
            direction = "positive"
        elif curr_score < prev_score:
            direction = "negative"
        else:
            direction = "stable"

        correction_required: bool = drift_magnitude > 0.1

        return {
            "previous_version": previous_version,
            "current_version": current_version,
            "drift_magnitude": drift_magnitude,
            "drift_direction": direction,
            "correction_required": correction_required,
            "detected_at": datetime.utcnow(),
        }

    def to_schema(self, result: dict[str, Any]) -> ConstitutionalDrift:
        """Convert a result dict into a ConstitutionalDrift model."""
        return ConstitutionalDrift(**result)
