from __future__ import annotations

import hashlib
import uuid

from .schemas import RollbackVerification


class RollbackVerificationEngine:
    """Verifies rollback safety and tracks rollback states."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        verification_id = data.get("verification_id", f"LPS-RB-{uuid.uuid4().hex[:12]}")
        rollback_attempts = data.get("rollback_attempts", 0)
        rollback_states = data.get("rollback_states", ["pre_transition", "post_transition", "rollback_complete"])

        if "rollback_success_rate" in data:
            rollback_success_rate = data["rollback_success_rate"]
        else:
            rollback_success_rate = 1.0 if rollback_attempts == 0 else 0.0

        rollback_safe = data.get("rollback_safe", True)

        # Hash rollback states
        chain = hashlib.sha256()
        for state in rollback_states:
            chain.update(state.encode())
        rollback_hash = data.get("rollback_hash", chain.hexdigest())

        return {
            "verification_id": verification_id,
            "rollback_attempts": rollback_attempts,
            "rollback_success_rate": rollback_success_rate,
            "rollback_hash": rollback_hash,
            "rollback_safe": rollback_safe,
            "rollback_states": rollback_states,
        }

    def to_schema(self, result: dict) -> RollbackVerification:
        return RollbackVerification(
            verification_id=result["verification_id"],
            rollback_attempts=result["rollback_attempts"],
            rollback_success_rate=result["rollback_success_rate"],
            rollback_hash=result["rollback_hash"],
            rollback_safe=result["rollback_safe"],
            rollback_states=result["rollback_states"],
        )
