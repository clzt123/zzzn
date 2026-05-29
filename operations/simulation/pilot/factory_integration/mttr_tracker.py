from __future__ import annotations

import hashlib
from typing import Any

from operations.simulation.pilot.factory_integration.schemas import MTTRImprovement


class MTTRImprovementTracker:
    """Computes MTTR before/after with SHA-256 evidence hash."""

    def __init__(self) -> None:
        self._mttr_before: float = 0.0
        self._mttr_after: float = 0.0
        self._categories: list[str] = []

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        if data is None:
            data = {}
        before = float(data.get("mttr_before_ms", data.get("mttr_before", 5000.0)))
        after = float(data.get("mttr_after_ms", data.get("mttr_after", 3000.0)))
        self._mttr_before = max(0.0, before)
        self._mttr_after = max(0.0, after)
        self._categories = list(data.get("incident_categories", data.get("categories", [])))
        if self._mttr_before > 0:
            improvement = round((self._mttr_before - self._mttr_after) / self._mttr_before, 4)
        else:
            improvement = 0.0
        improvement = max(0.0, min(1.0, improvement))
        return {
            "mttr_before_ms": self._mttr_before,
            "mttr_after_ms": self._mttr_after,
            "improvement_pct": improvement,
            "incident_categories": self._categories,
        }

    def to_schema(self, result: dict[str, Any] | None = None) -> MTTRImprovement:
        if result is None:
            result = {}
        categories = list(result.get("incident_categories", []))
        evidence_data = (
            f"{result.get('mttr_before_ms', 0.0)}:{result.get('mttr_after_ms', 0.0)}:"
            f"{result.get('improvement_pct', 0.0)}:{categories}"
        )
        evidence_hash = hashlib.sha256(evidence_data.encode("utf-8")).hexdigest()
        return MTTRImprovement(
            mttr_before_ms=float(result.get("mttr_before_ms", 0.0)),
            mttr_after_ms=float(result.get("mttr_after_ms", 0.0)),
            improvement_pct=float(result.get("improvement_pct", 0.0)),
            incident_categories=categories,
            evidence_hash=evidence_hash,
        )
