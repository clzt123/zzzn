"""executive/operational_command/autonomy_readiness â?operational autonomy readiness component"""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any, Dict

from operations.executive.operational_command.schemas import OperationalAutonomyReadiness


class OperationalAutonomyReadinessAssessor:
    """Assesses operational autonomy readiness."""

    def run(self, data: Any | None = None) -> dict:
        payload = data if isinstance(data, dict) else {}
        autonomy_level = payload.get("autonomy_level", "SUPERVISED")
        readiness_score = max(0.0, min(1.0, float(payload.get("readiness_score", 1.0))))
        autonomy_blockers = payload.get("autonomy_blockers", [])

        readiness_assessed_at = datetime.utcnow()

        raw = f"{autonomy_level}:{readiness_score}:{','.join(autonomy_blockers)}:{readiness_assessed_at.isoformat()}"
        autonomy_hash = hashlib.sha256(raw.encode()).hexdigest()

        readiness_id = f"EOC-OA-{uuid.uuid4().hex[:8]}"

        return {
            "readiness_id": readiness_id,
            "autonomy_level": autonomy_level,
            "readiness_score": readiness_score,
            "autonomy_blockers": list(autonomy_blockers),
            "readiness_assessed_at": readiness_assessed_at,
            "autonomy_hash": autonomy_hash,
        }

    def to_schema(self, result: dict) -> OperationalAutonomyReadiness:
        return OperationalAutonomyReadiness(**result)
