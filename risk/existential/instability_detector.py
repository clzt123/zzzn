"""risk/existential/instability_detector — existential governance instability detection"""

from __future__ import annotations

import hashlib
import uuid
from typing import Any

from risk.existential.schemas import ExistentialGovernanceInstability

PREFIX = "REX"


class ExistentialGovernanceInstabilityDetector:
    """Detects governance instability sources and computes instability index with cascade risk."""

    def detect(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}

        sources = data.get("sources", [])
        base_index = float(data.get("base_index", 0.0))
        cascade_sources = data.get("cascade_sources", [])

        # Normalize source list
        instability_sources: list[str] = []
        if isinstance(sources, list):
            instability_sources = [str(s) for s in sources if s]

        # Compute instability index from sources and base value
        source_contribution = len(instability_sources) * 5.0
        instability_index = min(100.0, round(max(0.0, base_index + source_contribution), 2))

        # Cascade risk: derived from cascade sources and instability index
        cascade_count = len(cascade_sources) if isinstance(cascade_sources, list) else 0
        cascade_risk = min(100.0, round(instability_index * 0.4 + cascade_count * 8.0, 2))

        # Hash sources for audit trail
        source_hash_input = "|".join(sorted(instability_sources))
        _ = hashlib.sha256(source_hash_input.encode()).hexdigest()

        return {
            "instability_sources": instability_sources,
            "instability_index": instability_index,
            "cascade_risk": cascade_risk,
        }

    def to_schema(self, result: dict[str, Any]) -> ExistentialGovernanceInstability:
        return ExistentialGovernanceInstability(
            instability_id=f"{PREFIX}-INS-{uuid.uuid4().hex[:8]}",
            instability_sources=result["instability_sources"],
            instability_index=result["instability_index"],
            cascade_risk=result["cascade_risk"],
        )
