from __future__ import annotations

import hashlib
import uuid

from governance.operations_council.schemas import GovernanceDriftReview, PREFIX


class GovernanceDriftReviewer:
    """Detects and measures governance drift from policy baselines."""

    def __init__(self) -> None:
        self._data: dict = {}

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        drift_id = data.get("drift_id", f"{PREFIX}-GD-{uuid.uuid4().hex[:8]}")
        drift_detected = data.get("drift_detected", False)
        drift_magnitude = data.get("drift_magnitude", 0.0)
        policy_deviations = data.get("policy_deviations", 0)
        drift_evidence = data.get("drift_evidence", [])

        raw = f"{drift_id}:{drift_detected}:{(drift_magnitude if drift_detected else 0.0):.4f}:{policy_deviations}"
        drift_hash = hashlib.sha256(raw.encode()).hexdigest()

        self._data = {
            "drift_id": drift_id,
            "drift_detected": drift_detected,
            "drift_magnitude": drift_magnitude,
            "policy_deviations": policy_deviations,
            "drift_evidence": list(drift_evidence),
            "drift_hash": drift_hash,
        }
        return self._data

    def to_schema(self, result: dict) -> GovernanceDriftReview:
        return GovernanceDriftReview(**result)
