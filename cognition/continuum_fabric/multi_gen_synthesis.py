from __future__ import annotations

import uuid
from typing import Any

from cognition.continuum_fabric.schemas import MultiGenerationalCognitionSynthesis


__version__: str = "1.0.0"

PREFIX = "CCF"


class MultiGenerationalCognitionSynthesisEngine:
    """Synthesises multi-generational cognition data into a unified result."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data: dict[str, Any] = data or {}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def process(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Merge data across generations and compute synthesis quality."""
        payload = data if data is not None else self._data

        generations_merged = int(payload.get("generations_merged", 0) or 0)
        cross_generation_insights = list(payload.get("cross_generation_insights") or payload.get("insights") or [])
        if not cross_generation_insights:
            cross_generation_insights = ["default-insight-0"]

        synthesis_quality = 1.0 - 1.0 / (1.0 + float(generations_merged) * 0.1)
        synthesis_confidence = synthesis_quality * 0.9

        return {
            "synthesis_id": f"{PREFIX}-MGS-{uuid.uuid4().hex[:8]}",
            "generations_merged": generations_merged,
            "synthesis_quality": round(synthesis_quality, 6),
            "cross_generation_insights": cross_generation_insights,
            "synthesis_confidence": round(synthesis_confidence, 6),
        }

    def to_schema(self, result: dict[str, Any]) -> MultiGenerationalCognitionSynthesis:
        """Convert a process result dict into a validated schema instance."""
        return MultiGenerationalCognitionSynthesis(**result)
