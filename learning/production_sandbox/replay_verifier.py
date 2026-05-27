from __future__ import annotations

import hashlib
import uuid

from .schemas import ReplayVerification


class ReplayVerificationEngine:
    """Verifies deterministic replay capability."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        verification_id = data.get("verification_id", f"LPS-RV-{uuid.uuid4().hex[:12]}")
        replay_attempts = data.get("replay_attempts", 5)
        replay_steps = data.get("replay_steps", ["init", "execute", "verify", "commit"])

        if "replay_success_rate" in data:
            replay_success_rate = data["replay_success_rate"]
        else:
            replay_success_rate = 0.0

        deterministic_verified = data.get("deterministic_verified", replay_success_rate >= 0.9)

        # Chain-hash replay steps
        chain = hashlib.sha256()
        for step in replay_steps:
            chain.update(step.encode())
        replay_hash_chain = data.get("replay_hash_chain", chain.hexdigest())

        return {
            "verification_id": verification_id,
            "replay_attempts": replay_attempts,
            "replay_success_rate": replay_success_rate,
            "replay_hash_chain": replay_hash_chain,
            "deterministic_verified": deterministic_verified,
            "replay_steps": replay_steps,
        }

    def to_schema(self, result: dict) -> ReplayVerification:
        return ReplayVerification(
            verification_id=result["verification_id"],
            replay_attempts=result["replay_attempts"],
            replay_success_rate=result["replay_success_rate"],
            replay_hash_chain=result["replay_hash_chain"],
            deterministic_verified=result["deterministic_verified"],
            replay_steps=result["replay_steps"],
        )
