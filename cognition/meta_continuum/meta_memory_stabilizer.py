from __future__ import annotations

import uuid
from typing import Any

from cognition.meta_continuum.schemas import MetaMemoryStabilization


__version__: str = "1.0.0"

PREFIX = "CMC"


class MetaMemoryStabilizer:
    """Stabilises meta-memory fragments across cycles and evaluates integrity."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data: dict[str, Any] = data or {}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def process(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Stabilise memory fragments and compute integrity and success metrics."""
        payload = data if data is not None else self._data

        memory_fragments = list(payload.get("memory_fragments") or payload.get("fragments") or [])
        if not memory_fragments:
            memory_fragments = ["default-fragment-0"]

        stabilization_cycles = int(payload.get("stabilization_cycles", 0) or 0)
        if stabilization_cycles == 0:
            stabilization_cycles = len(memory_fragments)

        memory_integrity = min(1.0, float(stabilization_cycles) / max(1.0, float(len(memory_fragments)) + 1.0))
        stabilization_success = memory_integrity >= 0.5

        return {
            "stabilization_id": f"{PREFIX}-MMS-{uuid.uuid4().hex[:8]}",
            "memory_fragments": memory_fragments,
            "stabilization_cycles": stabilization_cycles,
            "memory_integrity": round(memory_integrity, 6),
            "stabilization_success": stabilization_success,
        }

    def to_schema(self, result: dict[str, Any]) -> MetaMemoryStabilization:
        """Convert a process result dict into a validated schema instance."""
        return MetaMemoryStabilization(**result)
