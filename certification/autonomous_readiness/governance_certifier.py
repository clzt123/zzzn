from __future__ import annotations

import hashlib
import json
import uuid
from typing import Any, Dict, Optional

from .schemas import GovernanceApprovalCertification, PREFIX


class GovernanceApprovalCertifier:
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
        approval_hash = hashlib.sha256(
            json.dumps(payload, sort_keys=True).encode()
        ).hexdigest()

        return {
            "governance_gates_passed": passed,
            "governance_gates_total": total,
            "governance_score": score,
            "governance_verified": verified,
            "approval_hash": approval_hash,
        }

    def to_schema(self, result: Dict[str, Any]) -> GovernanceApprovalCertification:
        return GovernanceApprovalCertification(
            cert_id=f"{PREFIX}-GA-{uuid.uuid4().hex[:12]}",
            governance_gates_passed=result.get("governance_gates_passed", 0),
            governance_gates_total=result.get("governance_gates_total", 0),
            governance_score=result.get("governance_score", 0.0),
            governance_verified=result.get("governance_verified", False),
            approval_hash=result.get("approval_hash", ""),
        )
