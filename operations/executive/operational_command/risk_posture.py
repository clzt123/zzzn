"""executive/operational_command/risk_posture â?live risk posture analyzer component"""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any, Dict

from operations.executive.operational_command.schemas import LiveRiskPosture


class LiveRiskPostureAnalyzer:
    """Analyzes live risk posture."""

    def run(self, data: Any | None = None) -> dict:
        payload = data if isinstance(data, dict) else {}
        current_risk_level = payload.get("current_risk_level", "LOW")
        risk_indicators = payload.get("risk_indicators", [])
        risk_posture_score = max(0.0, min(1.0, float(payload.get("risk_posture_score", 1.0))))

        posture_timestamp = datetime.utcnow()

        raw = f"{current_risk_level}:{risk_posture_score}:{','.join(risk_indicators)}:{posture_timestamp.isoformat()}"
        posture_hash = hashlib.sha256(raw.encode()).hexdigest()

        posture_id = f"EOC-LR-{uuid.uuid4().hex[:8]}"

        return {
            "posture_id": posture_id,
            "current_risk_level": current_risk_level,
            "risk_indicators": list(risk_indicators),
            "risk_posture_score": risk_posture_score,
            "posture_timestamp": posture_timestamp,
            "posture_hash": posture_hash,
        }

    def to_schema(self, result: dict) -> LiveRiskPosture:
        return LiveRiskPosture(**result)
