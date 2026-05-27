from __future__ import annotations

"""PolicyEvolutionLineageTracker — full lineage tracking for policy evolution."""

import hashlib
from typing import Any

from evolution.policy_evolution.schemas import PolicyEvolutionLineage


class PolicyEvolutionLineageTracker:
    """Tracks the full evolution lineage of policies across all generations.

    Maintains the policy chain, detects fork points, and computes
    lineage integrity scores for audit and compliance.
    """

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Execute lineage tracking for a policy evolution chain.

        Parameters
        ----------
        data : dict | None
            Expected keys:
            - policy_chain (list[str])
            - evolution_steps (int, optional)
            - fork_points (list[str], optional)
            - lineage_id (str, optional)

        Returns
        -------
        dict[str, Any]
        """
        if data is None:
            data = {}

        policy_chain: list[str] = list(data.get("policy_chain", []))
        evolution_steps: int = int(data.get("evolution_steps", 0))
        fork_points: list[str] = list(data.get("fork_points", []))

        # Compute evolution steps if not provided
        if evolution_steps == 0 and policy_chain:
            evolution_steps = len(policy_chain)

        # Detect fork points if not provided
        if not fork_points and len(policy_chain) > 1:
            fork_points = self._detect_forks(policy_chain)

        # Lineage integrity: 1.0 if no forks, otherwise computed from fork ratio
        if not fork_points:
            lineage_integrity = 1.0
        else:
            fork_ratio = len(fork_points) / max(1, len(policy_chain))
            lineage_integrity = round(max(0.0, 1.0 - fork_ratio), 4)

        # SHA-256 hash
        hash_input = f"{'|'.join(policy_chain)}|{evolution_steps}|{','.join(fork_points)}"
        lineage_hash = hashlib.sha256(hash_input.encode("utf-8")).hexdigest()

        result: dict[str, Any] = {
            "lineage_id": data.get("lineage_id", ""),
            "policy_chain": policy_chain,
            "evolution_steps": evolution_steps,
            "lineage_integrity": lineage_integrity,
            "fork_points": fork_points,
            "lineage_hash": lineage_hash,
        }
        return result

    @staticmethod
    def _detect_forks(policy_chain: list[str]) -> list[str]:
        """Detect fork points in the policy chain where divergence occurs."""
        forks: list[str] = []
        for i in range(1, len(policy_chain)):
            prev_words = set(policy_chain[i - 1].lower().split())
            curr_words = set(policy_chain[i].lower().split())
            if prev_words and curr_words:
                overlap = prev_words & curr_words
                total = prev_words | curr_words
                if total:
                    similarity = len(overlap) / len(total)
                    # A significant drop in similarity indicates a potential fork
                    if similarity < 0.3:
                        forks.append(f"fork_at_step_{i}")
        return forks

    def to_schema(self, result: dict[str, Any]) -> PolicyEvolutionLineage:
        """Convert a result dict into a PolicyEvolutionLineage model."""
        return PolicyEvolutionLineage(
            lineage_id=result.get("lineage_id", ""),
            policy_chain=result.get("policy_chain", []),
            evolution_steps=result.get("evolution_steps", 0),
            lineage_integrity=result.get("lineage_integrity", 0.0),
            fork_points=result.get("fork_points", []),
            lineage_hash=result.get("lineage_hash", ""),
        )
