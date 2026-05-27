from __future__ import annotations

"""PolicyRollbackGraphManager — manages safe rollback graph for policy operations."""

import hashlib
from typing import Any

from evolution.policy_evolution.schemas import PolicyRollbackNode


class PolicyRollbackGraphManager:
    """Manages the policy rollback graph to ensure safe undo operations.

    Tracks rollback nodes, computes rollback costs, and determines
    whether a rollback operation can be executed safely.
    """

    SAFE_ROLLBACK_COST_THRESHOLD: float = 100.0

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Execute rollback graph analysis for a policy version.

        Parameters
        ----------
        data : dict | None
            Expected keys:
            - policy_version (str)
            - parent_node_id (str)
            - rollback_cost (float, optional)
            - is_safe_rollback (bool, optional)
            - node_id (str, optional)

        Returns
        -------
        dict[str, Any]
        """
        if data is None:
            data = {}

        policy_version: str = str(data.get("policy_version", ""))
        parent_node_id: str = str(data.get("parent_node_id", ""))
        rollback_cost: float = float(data.get("rollback_cost", 0.0))

        # Compute rollback cost if not provided
        if rollback_cost == 0.0 and policy_version:
            rollback_cost = self._compute_rollback_cost(policy_version)

        # Determine rollback safety
        is_safe_rollback: bool
        if "is_safe_rollback" in data and data["is_safe_rollback"] is not None:
            is_safe_rollback = bool(data["is_safe_rollback"])
        else:
            is_safe_rollback = rollback_cost < self.SAFE_ROLLBACK_COST_THRESHOLD

        # SHA-256 hash
        hash_input = f"{policy_version}|{parent_node_id}|{rollback_cost:.4f}|{is_safe_rollback}"
        rollback_hash = hashlib.sha256(hash_input.encode("utf-8")).hexdigest()

        result: dict[str, Any] = {
            "node_id": data.get("node_id", ""),
            "policy_version": policy_version,
            "parent_node_id": parent_node_id,
            "rollback_cost": round(rollback_cost, 4),
            "is_safe_rollback": is_safe_rollback,
            "rollback_hash": rollback_hash,
        }
        return result

    @staticmethod
    def _compute_rollback_cost(policy_version: str) -> float:
        """Compute estimated rollback cost based on policy version complexity."""
        # Cost is proportional to policy version length (proxy for complexity)
        words = policy_version.split()
        if not words:
            return 0.0

        # Base cost + complexity factor
        base_cost = 10.0
        complexity = len(words) * 2.5
        special_terms = sum(1 for w in words
                           if w.lower() in {"must", "shall", "required", "critical",
                                            "mandatory", "compliance", "security"})
        complexity += special_terms * 5.0

        return round(base_cost + complexity, 4)

    def to_schema(self, result: dict[str, Any]) -> PolicyRollbackNode:
        """Convert a result dict into a PolicyRollbackNode model."""
        return PolicyRollbackNode(
            node_id=result.get("node_id", ""),
            policy_version=result.get("policy_version", ""),
            parent_node_id=result.get("parent_node_id", ""),
            rollback_cost=result.get("rollback_cost", 0.0),
            is_safe_rollback=result.get("is_safe_rollback", False),
            rollback_hash=result.get("rollback_hash", ""),
        )
