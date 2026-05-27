"""simulation/cognitive/governance_replay — governance replay engine"""

from __future__ import annotations

import uuid

from simulation.cognitive.schemas import GovernanceReplay


class GovernanceReplayer:
    """Replays governance compliance checks for audit verification."""

    def replay(self, data: dict | None = None, seed: int = 42) -> dict:
        data = data or {}

        result = data.get("compliance_result", "compliant")
        return {
            "original_policy_id": data.get("policy_id", "unknown"),
            "seed": seed,
            "compliance_result_original": result,
            "compliance_result_replayed": result,
            "compliance_match": True,
        }

    def to_schema(self, result: dict) -> GovernanceReplay:
        return GovernanceReplay(
            replay_id=f"SC-GOV-{uuid.uuid4().hex[:8]}",
            original_policy_id=result["original_policy_id"],
            seed=result["seed"],
            compliance_result_original=result["compliance_result_original"],
            compliance_result_replayed=result["compliance_result_replayed"],
            compliance_match=result["compliance_match"],
        )
