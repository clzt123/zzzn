from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any

from cognition.meta_continuum.schemas import IntelligenceLineageSynthesis


__version__: str = "1.0.0"

PREFIX = "CMC"


class IntelligenceLineageSynthesisEngine:
    """Synthesizes intelligence lineages using SHA-256 synthesis hashing."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data: dict[str, Any] = data or {}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def process(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Synthesize intelligence lineages and compute confidence via SHA-256 hash."""
        payload = data if data is not None else self._data

        source_intelligences = list(payload.get("source_intelligences") or payload.get("intelligences") or [])
        if not source_intelligences:
            source_intelligences = ["default-intelligence-0"]

        synthesized_insights = list(payload.get("synthesized_insights") or payload.get("insights") or [])
        if not synthesized_insights:
            synthesized_insights = ["default-insight-0"]

        raw = "++".join(source_intelligences) + "##" + "..".join(synthesized_insights) + datetime.utcnow().isoformat()
        synthesis_digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
        synthesis_confidence = (int(synthesis_digest[-4:], 16) % 1000) / 1000.0

        lineage_coverage = min(1.0, float(len(synthesized_insights)) / max(1.0, float(len(source_intelligences))))

        return {
            "synthesis_id": f"{PREFIX}-ILS-{uuid.uuid4().hex[:8]}",
            "source_intelligences": source_intelligences,
            "synthesized_insights": synthesized_insights,
            "synthesis_confidence": round(synthesis_confidence, 6),
            "lineage_coverage": round(lineage_coverage, 6),
        }

    def to_schema(self, result: dict[str, Any]) -> IntelligenceLineageSynthesis:
        """Convert a process result dict into a validated schema instance."""
        return IntelligenceLineageSynthesis(**result)
