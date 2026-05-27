from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any

from cognition.meta_continuum.schemas import LongHorizonReasoningInheritance


__version__: str = "1.0.0"

PREFIX = "CMC"


class LongHorizonReasoningInheritanceEngine:
    """Analyses long-horizon reasoning lineage with SHA-256 temporal consistency hashing."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data: dict[str, Any] = data or {}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def process(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Compute long-horizon reasoning inheritance metrics with SHA-256 lineage hash."""
        payload = data if data is not None else self._data

        reasoning_lineage = list(payload.get("reasoning_lineage") or payload.get("lineage") or [])
        if not reasoning_lineage:
            reasoning_lineage = ["default-reasoning-0"]

        horizon_depth = int(payload.get("horizon_depth", 0) or 0)
        if horizon_depth == 0:
            horizon_depth = len(reasoning_lineage)

        raw = "|".join(reasoning_lineage) + datetime.utcnow().isoformat()
        lineage_digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
        inheritance_coherence = (int(lineage_digest[:4], 16) % 1000) / 1000.0

        cross_temporal_consistency = max(0.0, min(1.0, inheritance_coherence * (float(horizon_depth) / max(1.0, float(len(reasoning_lineage)) + 1.0))))

        return {
            "inheritance_id": f"{PREFIX}-LHRI-{uuid.uuid4().hex[:8]}",
            "reasoning_lineage": reasoning_lineage,
            "horizon_depth": horizon_depth,
            "inheritance_coherence": round(inheritance_coherence, 6),
            "cross_temporal_consistency": round(cross_temporal_consistency, 6),
        }

    def to_schema(self, result: dict[str, Any]) -> LongHorizonReasoningInheritance:
        """Convert a process result dict into a validated schema instance."""
        return LongHorizonReasoningInheritance(**result)
