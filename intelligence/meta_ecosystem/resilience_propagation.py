"""Resilient Ecosystem Propagation Engine."""

from __future__ import annotations

import hashlib
import uuid
from typing import Any

from .schemas import ResilientEcosystemPropagation


class ResilientEcosystemPropagationEngine:
    """Engine for resilient ecosystem propagation with SHA-256 propagation signatures."""

    def propagate(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Propagate ecosystem resilience to target ecosystems and generate signatures.

        Args:
            data: Optional dictionary with keys: propagation_id, source_ecosystem,
                  propagation_targets, resilience_transfer_rate.

        Returns:
            A dict containing propagation results with computed transfer rate and signature.
        """
        if data is None:
            data = {}

        propagation_id = data.get("propagation_id", f"IME-PRP-{uuid.uuid4().hex[:8]}")
        source_ecosystem = data.get("source_ecosystem", "")
        propagation_targets = data.get("propagation_targets", [])

        # Compute resilience transfer rate
        resilience_transfer_rate = data.get("resilience_transfer_rate", 0.0)
        if not resilience_transfer_rate:
            target_count = len(propagation_targets)
            resilience_transfer_rate = round(min(1.0, target_count * 0.2), 4)

        # Generate SHA-256 propagation signature
        signature_payload = (
            f"{propagation_id}:{source_ecosystem}:"
            f"{'.'.join(sorted(propagation_targets))}:{resilience_transfer_rate}"
        )
        propagation_signature = hashlib.sha256(signature_payload.encode("utf-8")).hexdigest()

        return {
            "propagation_id": propagation_id,
            "source_ecosystem": source_ecosystem,
            "propagation_targets": propagation_targets,
            "resilience_transfer_rate": resilience_transfer_rate,
            "propagation_signature": propagation_signature,
        }

    def to_schema(self, result: dict[str, Any]) -> ResilientEcosystemPropagation:
        """Convert propagation result dict to a ResilientEcosystemPropagation schema instance."""
        return ResilientEcosystemPropagation(**result)
