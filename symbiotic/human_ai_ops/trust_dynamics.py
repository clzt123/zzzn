from __future__ import annotations

import hashlib
import statistics
from typing import Optional

from symbiotic.human_ai_ops.schemas import AITrustDynamicModel

__version__: str = "1.0.0"


class AITrustDynamicModeler:
    """Models the dynamic trajectory of operator trust in the AI system."""

    def run(self, data: Optional[dict] = None) -> dict:
        if data is None:
            data = {}

        operator_id = str(data.get("operator_id", "anon"))
        trust_score = round(float(data.get("trust_score", 0.0)), 4)
        trust_trajectory = list(data.get("trust_trajectory", []))
        calibration_events = int(data.get("calibration_events", 0))

        # Clamp
        trust_score = max(0.0, min(1.0, trust_score))
        calibration_events = max(0, calibration_events)
        trust_trajectory = [round(max(0.0, min(1.0, float(v))), 4) for v in trust_trajectory]

        # Volatility = std dev of trajectory
        if len(trust_trajectory) > 1:
            trust_volatility = round(float(statistics.stdev(trust_trajectory)), 4)
        else:
            trust_volatility = 0.0

        # Hash based on data content ONLY (no random IDs)
        hash_input = f"{operator_id}|{trust_score:.4f}|{','.join(f'{v:.4f}' for v in trust_trajectory)}|{calibration_events}"
        trust_hash = hashlib.sha256(hash_input.encode("utf-8")).hexdigest()

        return {
            "operator_id": operator_id,
            "trust_score": trust_score,
            "trust_trajectory": trust_trajectory,
            "trust_volatility": trust_volatility,
            "calibration_events": calibration_events,
            "trust_hash": trust_hash,
        }

    def to_schema(self, result: dict) -> AITrustDynamicModel:
        return AITrustDynamicModel(
            operator_id=result["operator_id"],
            trust_score=result["trust_score"],
            trust_trajectory=result["trust_trajectory"],
            trust_volatility=result["trust_volatility"],
            calibration_events=result["calibration_events"],
            trust_hash=result["trust_hash"],
        )
