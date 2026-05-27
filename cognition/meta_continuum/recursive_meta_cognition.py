from __future__ import annotations

import uuid
from typing import Any

from cognition.meta_continuum.schemas import RecursiveMetaCognitionFabric


__version__: str = "1.0.0"

PREFIX = "CMC"


class RecursiveMetaCognitionFabricBuilder:
    """Processes recursive meta-cognition data and builds a schema-compliant result."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data: dict[str, Any] = data or {}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def process(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyse supplied data and return a structured result dict."""
        payload = data if data is not None else self._data

        recursion_layers = int(payload.get("recursion_layers", 0) or 0)
        self_reference_depth = int(payload.get("self_reference_depth", 0) or 0)

        meta_cognition_coherence = 1.0 / (1.0 + float(recursion_layers) * 0.05)
        fabric_stability = max(0.0, min(1.0, meta_cognition_coherence - float(self_reference_depth) * 0.01))

        return {
            "fabric_id": f"{PREFIX}-RMCF-{uuid.uuid4().hex[:8]}",
            "recursion_layers": recursion_layers,
            "self_reference_depth": self_reference_depth,
            "meta_cognition_coherence": round(meta_cognition_coherence, 6),
            "fabric_stability": round(fabric_stability, 6),
        }

    def to_schema(self, result: dict[str, Any]) -> RecursiveMetaCognitionFabric:
        """Convert a process result dict into a validated schema instance."""
        return RecursiveMetaCognitionFabric(**result)
