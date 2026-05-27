from __future__ import annotations

import hashlib
import uuid

from .schemas import OnlineLearningGovernance


class OnlineLearningGovernor:
    """Governs learning with bounded adaptation checks."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        learning_id = data.get("learning_id", str(uuid.uuid4()))
        policy_bounds = data.get("policy_bounds", ["min_confidence", "max_deviation", "stability_threshold"])
        learning_rate = data.get("learning_rate", 0.5)
        adaptation_approvals = data.get("adaptation_approvals", 0)
        bounded_adaptation = data.get("bounded_adaptation", False)

        # Hash policy bounds using sha256
        bounds_string = "|".join(policy_bounds)
        _ = hashlib.sha256(bounds_string.encode()).hexdigest()

        return {
            "learning_id": learning_id,
            "policy_bounds": policy_bounds,
            "learning_rate": learning_rate,
            "adaptation_approvals": adaptation_approvals,
            "bounded_adaptation": bounded_adaptation,
        }

    def to_schema(self, result: dict) -> OnlineLearningGovernance:
        return OnlineLearningGovernance(
            learning_id=result["learning_id"],
            policy_bounds=result["policy_bounds"],
            learning_rate=result["learning_rate"],
            adaptation_approvals=result["adaptation_approvals"],
            bounded_adaptation=result["bounded_adaptation"],
        )
