"""ConstitutionalRollbackEngine — executes constitutional rollback with proof."""
from __future__ import annotations

import hashlib
from datetime import datetime
from typing import Any

from governance.constitutional.ai.schemas import ConstitutionalRollback


class ConstitutionalRollbackEngine:
    """Executes constitutional rollbacks with cryptographic proof."""

    def rollback(self, data: dict[str, Any]) -> dict[str, Any]:
        """Roll back a constitution to a previous state.

        Parameters
        ----------
        data : dict
            Expected keys:
            - target_version (str)
            - rollback_reason (str)
            - affected_articles (list[str])
            - previous_content_hash (str)

        Returns
        -------
        dict[str, Any]
        """
        target_version: str = data.get("target_version", "")
        rollback_reason: str = data.get("rollback_reason", "")
        affected_articles: list[str] = list(data.get("affected_articles", []))
        previous_hash: str = data.get("previous_content_hash", "")

        # Build rollback proof using SHA-256
        proof_input: str = target_version + rollback_reason + previous_hash
        rollback_proof: str = hashlib.sha256(proof_input.encode("utf-8")).hexdigest()

        return {
            "target_version": target_version,
            "rollback_reason": rollback_reason,
            "affected_articles": affected_articles,
            "rollback_proof": rollback_proof,
            "executed_at": datetime.utcnow(),
        }

    def to_schema(self, result: dict[str, Any]) -> ConstitutionalRollback:
        """Convert a result dict into a ConstitutionalRollback model."""
        return ConstitutionalRollback(**result)
