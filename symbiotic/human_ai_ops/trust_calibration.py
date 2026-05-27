from __future__ import annotations

import hashlib
from typing import Optional

from symbiotic.human_ai_ops.schemas import TrustCalibrationEvent


__version__: str = "1.0.0"


class TrustCalibrationEngine:
    """Engine that processes trust calibration events (before/after snapshots)."""

    def run(self, data: Optional[dict] = None) -> dict:
        if data is None:
            data = {}

        operator_id = str(data.get("operator_id", "anon"))
        trust_before = round(float(data.get("trust_before", 0.0)), 4)
        trust_after = round(float(data.get("trust_after", 0.0)), 4)
        calibration_trigger = str(data.get("calibration_trigger", ""))

        # Clamp
        trust_before = max(0.0, min(1.0, trust_before))
        trust_after = max(0.0, min(1.0, trust_after))

        # Calibration delta = after - before
        calibration_delta = round(trust_after - trust_before, 4)

        hash_input = f"{operator_id}|{trust_before:.4f}|{trust_after:.4f}|{calibration_trigger}"
        calibration_hash = hashlib.sha256(hash_input.encode("utf-8")).hexdigest()

        return {
            "operator_id": operator_id,
            "trust_before": trust_before,
            "trust_after": trust_after,
            "calibration_trigger": calibration_trigger,
            "calibration_delta": calibration_delta,
            "calibration_hash": calibration_hash,
        }

    def to_schema(self, result: dict) -> TrustCalibrationEvent:
        return TrustCalibrationEvent(
            operator_id=result["operator_id"],
            trust_before=result["trust_before"],
            trust_after=result["trust_after"],
            calibration_trigger=result["calibration_trigger"],
            calibration_hash=result["calibration_hash"],
        )
