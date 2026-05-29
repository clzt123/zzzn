"""PolicyMutationEngine — applies controlled policy mutations with rollback hash."""
from __future__ import annotations

import hashlib
from typing import Any

from governance.constitutional.ai.schemas import PolicyMutation


class PolicyMutationEngine:
    """Applies controlled policy mutations and generates cryptographic signatures."""

    def mutate(self, data: dict[str, Any]) -> dict[str, Any]:
        """Mutate a policy and produce a rollback hash.

        Parameters
        ----------
        data : dict
            Expected keys:
            - original_policy (str)
            - mutation_type (str, default "controlled")
            - mutation_delta (str) — text to append/prepend to original

        Returns
        -------
        dict[str, Any]
        """
        original: str = data.get("original_policy", "")
        mutation_type: str = data.get("mutation_type", "controlled")
        delta: str = data.get("mutation_delta", "")

        # Build the mutated policy
        if mutation_type == "prepend":
            mutated = delta + original
        else:  # controlled / append
            mutated = original + (" " + delta if delta else "")

        # Cryptographic signatures
        mutation_signature: str = hashlib.sha256(
            (original + delta).encode("utf-8")
        ).hexdigest()
        rollback_hash: str = hashlib.sha256(
            (mutated + original).encode("utf-8")
        ).hexdigest()

        approved: bool = len(original) > 0 and len(delta) > 0
        mutation_score: float = round(len(delta) / max(len(original), 1), 4)

        return {
            "original_policy": original,
            "mutated_policy": mutated,
            "mutation_type": mutation_type,
            "mutation_signature": mutation_signature,
            "approved": approved,
            "rollback_hash": rollback_hash,
            "mutation_score": mutation_score,
        }

    def to_schema(self, result: dict[str, Any]) -> PolicyMutation:
        """Convert a result dict into a PolicyMutation model."""
        return PolicyMutation(**result)
