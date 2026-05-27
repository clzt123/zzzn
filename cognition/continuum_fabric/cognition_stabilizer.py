from __future__ import annotations

import uuid
from typing import Any

from cognition.continuum_fabric.schemas import AutonomousCognitionStabilization


__version__: str = "1.0.0"

PREFIX = "CCF"


class AutonomousCognitionStabilizer:
    """Stabilises autonomous cognition by analysing and mitigating instability sources."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data: dict[str, Any] = data or {}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def process(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyse instability sources and compute stabilisation metrics."""
        payload = data if data is not None else self._data

        instability_sources = list(payload.get("instability_sources") or payload.get("sources") or [])
        if not instability_sources:
            instability_sources = ["default-instability-0"]

        stabilization_actions = int(payload.get("stabilization_actions", 0) or 0)
        if stabilization_actions == 0:
            stabilization_actions = len(instability_sources)

        stability_achieved = min(1.0, float(stabilization_actions) / max(1.0, float(len(instability_sources)) + 1.0))
        stabilization_success = stability_achieved > 0.5

        return {
            "stabilization_id": f"{PREFIX}-ACS-{uuid.uuid4().hex[:8]}",
            "instability_sources": instability_sources,
            "stabilization_actions": stabilization_actions,
            "stability_achieved": round(stability_achieved, 6),
            "stabilization_success": stabilization_success,
        }

    def to_schema(self, result: dict[str, Any]) -> AutonomousCognitionStabilization:
        """Convert a process result dict into a validated schema instance."""
        return AutonomousCognitionStabilization(**result)
