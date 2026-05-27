from __future__ import annotations

import hashlib
import json
import uuid
from typing import Any, Dict, Optional

from .schemas import DeterministicReplayCertification, PREFIX


class DeterministicReplayCertifier:
    def run(self, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        passed: int = 0
        total: int = 0

        if data is not None:
            passed = int(data.get("passed", 0))
            total = int(data.get("total", 0))
            if total == 0:
                total = passed  # avoid division by zero

        score = passed / max(total, 1)
        verified = score >= 0.8

        payload = {
            "passed": passed,
            "total": total,
            "score": score,
        }
        replay_hash_chain = hashlib.sha256(
            json.dumps(payload, sort_keys=True).encode()
        ).hexdigest()

        return {
            "replay_tests_passed": passed,
            "replay_tests_total": total,
            "replay_certification_score": score,
            "deterministic_verified": verified,
            "replay_hash_chain": replay_hash_chain,
        }

    def to_schema(self, result: Dict[str, Any]) -> DeterministicReplayCertification:
        return DeterministicReplayCertification(
            cert_id=f"{PREFIX}-DR-{uuid.uuid4().hex[:12]}",
            replay_tests_passed=result.get("replay_tests_passed", 0),
            replay_tests_total=result.get("replay_tests_total", 0),
            replay_certification_score=result.get("replay_certification_score", 0.0),
            deterministic_verified=result.get("deterministic_verified", False),
            replay_hash_chain=result.get("replay_hash_chain", ""),
        )
