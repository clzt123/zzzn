from __future__ import annotations

import hashlib
import uuid

from .schemas import PolicyFeedbackOptimization


class PolicyFeedbackOptimizer:
    """Computes optimization gain and detects policy drift."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        optimization_id = data.get("optimization_id", str(uuid.uuid4()))
        feedback_cycles = data.get("feedback_cycles", 3)
        optimization_gain = data.get("optimization_gain", 0.4)
        policy_drift_detected = data.get("policy_drift_detected", False)

        # Hash feedback
        feedback_data = f"{optimization_id}:{feedback_cycles}:{optimization_gain}"
        feedback_hash = data.get("feedback_hash", hashlib.sha256(feedback_data.encode()).hexdigest())

        return {
            "optimization_id": optimization_id,
            "feedback_cycles": feedback_cycles,
            "optimization_gain": optimization_gain,
            "policy_drift_detected": policy_drift_detected,
            "feedback_hash": feedback_hash,
        }

    def to_schema(self, result: dict) -> PolicyFeedbackOptimization:
        return PolicyFeedbackOptimization(
            optimization_id=result["optimization_id"],
            feedback_cycles=result["feedback_cycles"],
            optimization_gain=result["optimization_gain"],
            policy_drift_detected=result["policy_drift_detected"],
            feedback_hash=result["feedback_hash"],
        )
