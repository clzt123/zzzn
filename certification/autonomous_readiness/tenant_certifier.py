from __future__ import annotations

import hashlib
import json
import uuid
from typing import Any, Dict, Optional

from .schemas import TenantIsolationCertification, PREFIX


class TenantIsolationCertifier:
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
        isolation_hash = hashlib.sha256(
            json.dumps(payload, sort_keys=True).encode()
        ).hexdigest()

        return {
            "tenants_validated": validated,
            "isolation_violations": violations,
            "isolation_score": score,
            "tenant_isolation_verified": verified,
            "isolation_hash": isolation_hash,
        }

    def to_schema(self, result: Dict[str, Any]) -> TenantIsolationCertification:
        return TenantIsolationCertification(
            cert_id=f"{PREFIX}-TI-{uuid.uuid4().hex[:12]}",
            tenants_validated=result.get("tenants_validated", 0),
            isolation_violations=result.get("isolation_violations", 0),
            isolation_score=result.get("isolation_score", 0.0),
            tenant_isolation_verified=result.get("tenant_isolation_verified", False),
            isolation_hash=result.get("isolation_hash", ""),
        )
