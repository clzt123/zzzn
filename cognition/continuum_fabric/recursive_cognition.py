from __future__ import annotations

import uuid
from typing import Any

from cognition.continuum_fabric.schemas import RecursiveCognitionContinuum


__version__: str = "1.0.0"

PREFIX = "CCF"


class RecursiveCognitionContinuumBuilder:
    """Processes recursive cognition data and maps results to a schema object."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data: dict[str, Any] = data or {}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def process(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyse the supplied data and return a structured result dict."""
        payload = data if data is not None else self._data

        recursion_depth = int(payload.get("recursion_depth", 0) or 0)
        self_reference_loops = int(payload.get("self_reference_loops", 0) or 0)

        recursion_stability = 1.0 / (1.0 + float(recursion_depth) * 0.01)
        continuum_coherence = max(0.0, min(1.0, recursion_stability - float(self_reference_loops) * 0.005))

        return {
            "continuum_id": f"{PREFIX}-RCC-{uuid.uuid4().hex[:8]}",
            "recursion_depth": recursion_depth,
            "self_reference_loops": self_reference_loops,
            "recursion_stability": round(recursion_stability, 6),
            "continuum_coherence": round(continuum_coherence, 6),
        }

    def to_schema(self, result: dict[str, Any]) -> RecursiveCognitionContinuum:
        """Convert a process result dict into a validated schema instance."""
        return RecursiveCognitionContinuum(**result)
