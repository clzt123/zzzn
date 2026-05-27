"""Cross-Enterprise Cognition Engine."""

from __future__ import annotations

import hashlib
from typing import Any

from .schemas import CrossEnterpriseCognition


class CrossEnterpriseCognitionEngine:
    """Engine for exchanging and hashing cross-enterprise cognition data."""

    def exchange(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Exchange cognition data between enterprises and hash shared intelligence.

        Args:
            data: Optional dictionary with keys: cognition_id, source_enterprise,
                  target_enterprise, cognition_type, propagation_trust_score.

        Returns:
            A dict containing the exchange result with a shared intelligence hash.
        """
        if data is None:
            data = {}

        cognition_id = data.get("cognition_id", "COG-00000000")
        source_enterprise = data.get("source_enterprise", "")
        target_enterprise = data.get("target_enterprise", "")
        cognition_type = data.get("cognition_type", "")
        propagation_trust_score = data.get("propagation_trust_score", 0.0)

        # Build shared intelligence hash using hashlib.sha256
        hash_input = f"{source_enterprise}:{target_enterprise}:{cognition_type}"
        shared_intelligence_hash = hashlib.sha256(hash_input.encode("utf-8")).hexdigest()

        return {
            "cognition_id": cognition_id,
            "source_enterprise": source_enterprise,
            "target_enterprise": target_enterprise,
            "cognition_type": cognition_type,
            "shared_intelligence_hash": shared_intelligence_hash,
            "propagation_trust_score": propagation_trust_score,
        }

    def to_schema(self, result: dict[str, Any]) -> CrossEnterpriseCognition:
        """Convert exchange result dict to a CrossEnterpriseCognition schema instance."""
        return CrossEnterpriseCognition(**result)
