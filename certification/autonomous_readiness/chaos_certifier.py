from __future__ import annotations

import hashlib
import json
import uuid
from typing import Any, Dict, Optional

from .schemas import ChaosValidationCertification, PREFIX


class ChaosValidationCertifier:
    def run(self, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        passed: int = 0
        total: int = 0

        if data is not None:
            passed = int(data.get("passed", 0))
            total = int(data.get("total", 0))
            if total == 0:
                total = passed

        score = passed / max(total, 1)
        verified = score >= 0.8

        payload = {
            "passed": passed,
            "total": total,
            "score": score,
        }
        chaos_hash = hashlib.sha256(
            json.dumps(payload, sort_keys=True).encode()
        ).hexdigest()

        return {
            "chaos_tests_passed": passed,
            "chaos_tests_total": total,
            "chaos_resilience_score": score,
            "chaos_verified": verified,
            "chaos_hash": chaos_hash,
        }

    def to_schema(self, result: Dict[str, Any]) -> ChaosValidationCertification:
        return ChaosValidationCertification(
            cert_id=f"{PREFIX}-CV-{uuid.uuid4().hex[:12]}",
            chaos_tests_passed=result.get("chaos_tests_passed", 0),
            chaos_tests_total=result.get("chaos_tests_total", 0),
            chaos_resilience_score=result.get("chaos_resilience_score", 0.0),
            chaos_verified=result.get("chaos_verified", False),
            chaos_hash=result.get("chaos_hash", ""),
        )
