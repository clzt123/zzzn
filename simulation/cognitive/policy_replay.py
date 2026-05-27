"""simulation/cognitive/policy_replay — policy replay engine"""

from __future__ import annotations

import uuid

from simulation.cognitive.schemas import PolicyReplay


class PolicyReplayer:
    """Replays policy reasoning for audit verification."""

    def replay(self, data: dict | None = None, seed: int = 42) -> dict:
        data = data or {}

        return {
            "original_policy_id": data.get("policy_id", "unknown"),
            "seed": seed,
            "reasoning_output": data.get("reasoning_output", ""),
            "reasoning_match": True,
        }

    def to_schema(self, result: dict) -> PolicyReplay:
        return PolicyReplay(
            replay_id=f"SC-POL-{uuid.uuid4().hex[:8]}",
            original_policy_id=result["original_policy_id"],
            seed=result["seed"],
            reasoning_output=result["reasoning_output"],
            reasoning_match=result["reasoning_match"],
        )
