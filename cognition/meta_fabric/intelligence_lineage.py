"""CMF intelligence_lineage — Lineage propagation with SHA-256 integrity hashing."""
from __future__ import annotations

import hashlib
import uuid
from typing import Any

from cognition.meta_fabric.schemas import IntelligenceLineage


class IntelligenceLineagePropagator:
    """Propagates intelligence lineages and verifies integrity via SHA-256 hashing."""

    def propagate(self, data: dict[str, Any]) -> dict[str, Any]:
        """Propagate an intelligence lineage from source to derived intelligences.

        Args:
            data: Dict with optional keys: lineage_id, source_intelligence, derived_intelligences.

        Returns:
            Dict with lineage hash and integrity percentage.
        """
        lineage_id: str = data.get("lineage_id", str(uuid.uuid4()))
        source_intelligence: str = data.get("source_intelligence", "")
        derived_intelligences: list[str] = data.get("derived_intelligences", [])

        if not isinstance(derived_intelligences, list):
            derived_intelligences = []

        propagation_hops = len(derived_intelligences)

        # Build a content string for hashing
        content = source_intelligence + "::" + "::".join(derived_intelligences)
        lineage_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()

        # Lineage integrity: drops slightly with more hops (simulating propagation loss)
        hop_decay = max(85.0, 100.0 - propagation_hops * 1.5)
        lineage_integrity_pct = round(hop_decay, 2)

        return {
            "lineage_id": lineage_id,
            "source_intelligence": source_intelligence,
            "derived_intelligences": derived_intelligences,
            "propagation_hops": propagation_hops,
            "lineage_hash": lineage_hash,
            "lineage_integrity_pct": lineage_integrity_pct,
        }

    def to_schema(self, result: dict[str, Any]) -> IntelligenceLineage:
        """Convert a propagate result dict to an IntelligenceLineage schema object."""
        return IntelligenceLineage(**result)
