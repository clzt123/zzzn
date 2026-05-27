from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any

from cognition.meta_continuum.schemas import CivilizationSemanticContinuity


__version__: str = "1.0.0"

PREFIX = "CMC"


class CivilizationSemanticContinuityEngine:
    """Analyses semantic continuity across civilizational domains using SHA-256 hashing."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data: dict[str, Any] = data or {}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def process(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Compute semantic continuity metrics using SHA-256 domain hashing."""
        payload = data if data is not None else self._data

        semantic_domains = list(payload.get("semantic_domains") or payload.get("domains") or [])
        if not semantic_domains:
            semantic_domains = ["default-domain-0"]

        cross_domain_mappings = int(payload.get("cross_domain_mappings", 0) or 0)
        if cross_domain_mappings == 0:
            cross_domain_mappings = len(semantic_domains) - 1 if len(semantic_domains) > 1 else 1

        raw = "::".join(semantic_domains) + datetime.utcnow().isoformat()
        domain_digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
        semantic_coherence = (int(domain_digest[-4:], 16) % 1000) / 1000.0

        continuity_preservation = max(0.0, min(1.0, semantic_coherence * (float(cross_domain_mappings) / max(1.0, float(len(semantic_domains))))))

        return {
            "continuity_id": f"{PREFIX}-CSC-{uuid.uuid4().hex[:8]}",
            "semantic_domains": semantic_domains,
            "cross_domain_mappings": cross_domain_mappings,
            "semantic_coherence": round(semantic_coherence, 6),
            "continuity_preservation": round(continuity_preservation, 6),
        }

    def to_schema(self, result: dict[str, Any]) -> CivilizationSemanticContinuity:
        """Convert a process result dict into a validated schema instance."""
        return CivilizationSemanticContinuity(**result)
