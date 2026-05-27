from __future__ import annotations

import hashlib
import json
import uuid
from typing import Any, Dict, Optional

from .schemas import RollbackCertification, PREFIX


class RollbackCertificationEngine:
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
        safe_rollback_hash = hashlib.sha256(
            json.dumps(payload, sort_keys=True).encode()
        ).hexdigest()

        return {
            "rollback_tests_passed": passed,
            "rollback_tests_total": total,
            "rollback_certification_score": score,
            "rollback_verified": verified,
            "safe_rollback_hash": safe_rollback_hash,
        }

    def to_schema(self, result: Dict[str, Any]) -> RollbackCertification:
        return RollbackCertification(
            cert_id=f"{PREFIX}-RC-{uuid.uuid4().hex[:12]}",
            rollback_tests_passed=result.get("rollback_tests_passed", 0),
            rollback_tests_total=result.get("rollback_tests_total", 0),
            rollback_certification_score=result.get("rollback_certification_score", 0.0),
            rollback_verified=result.get("rollback_verified", False),
            safe_rollback_hash=result.get("safe_rollback_hash", ""),
        )
