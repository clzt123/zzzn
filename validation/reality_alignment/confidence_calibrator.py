from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Optional

from .schemas import ConfidenceCalibration


class ConfidenceCalibrator:
    """Calibrates confidence scores and applies overconfidence penalties."""

    PREFIX = "RVA"

    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        data = data or {}
        confidence = data.get("calibrated_confidence", 0.75)
        penalty = data.get("overconfidence_penalty", 0.10)
        samples = data.get("calibration_samples", 100)

        # A well-calibrated model has calibrated_confidence high, penalty low
        calibrated = min(max(float(confidence), 0.0), 1.0)
        penalty_val = min(max(float(penalty), 0.0), 1.0)
        is_calibrated = calibrated > 0.70 and penalty_val < 0.30

        return {
            "calibration_id": f"{self.PREFIX}-CC-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}",
            "calibrated_confidence": calibrated,
            "overconfidence_penalty": penalty_val,
            "calibration_samples": max(int(samples), 0),
            "is_well_calibrated": is_calibrated,
        }

    def to_schema(self, result: dict[str, Any]) -> ConfidenceCalibration:
        return ConfidenceCalibration(**result)
