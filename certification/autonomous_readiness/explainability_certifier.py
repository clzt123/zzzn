from __future__ import annotations

import hashlib
import json
import uuid
from typing import Any, Dict, Optional

from .schemas import ExplainabilityCertification, PREFIX


class ExplainabilityCertifier:
    def run(self, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        validated: int = 0
        violations: int = 0

        if data is not None:
            validated = int(data.get("validated", 0))
            violations = int(data.get("violations", 0))

        total = validated + violations
        score = validated / max(total, 1)
        verified = score >= 0.8 and violations == 0

        payload = {
            "validated": validated,
            "violations": violations,
            "score": score,
        }
        explanation_hash = hashlib.sha256(
            json.dumps(payload, sort_keys=True).encode()
        ).hexdigest()

        return {
            "explainability_score": score,
            "explanations_validated": validated,
            "black_box_violations": violations,
            "explainability_verified": verified,
            "explanation_hash": explanation_hash,
        }

    def to_schema(self, result: Dict[str, Any]) -> ExplainabilityCertification:
        return ExplainabilityCertification(
            cert_id=f"{PREFIX}-EC-{uuid.uuid4().hex[:12]}",
            explainability_score=result.get("explainability_score", 0.0),
            explanations_validated=result.get("explanations_validated", 0),
            black_box_violations=result.get("black_box_violations", 0),
            explainability_verified=result.get("explainability_verified", False),
            explanation_hash=result.get("explanation_hash", ""),
        )
