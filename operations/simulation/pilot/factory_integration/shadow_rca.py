from __future__ import annotations

import hashlib
from typing import Any

from operations.simulation.pilot.factory_integration.schemas import PREFIX, _gen_id, _sha256, ShadowModeRCA


class ShadowRCATracker:
    """Tracks Root Cause Analysis in shadow mode (zero production impact)."""

    def __init__(self) -> None:
        self._rca_count: int = 0
        self._accuracy_sum: float = 0.0
        self._patterns: list[str] = []

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        if data is None:
            data = {}
        patterns = data.get("rca_patterns", [])
        if isinstance(patterns, list):
            self._patterns = list(patterns)
        count = data.get("shadow_rca_count", data.get("count", 10))
        accuracy = data.get("rca_accuracy", data.get("accuracy", 0.85))
        self._rca_count = max(0, int(count))
        self._accuracy_sum = float(accuracy)
        return {
            "shadow_rca_count": self._rca_count,
            "rca_accuracy": round(float(accuracy), 4),
            "production_impact": 0.0,
            "rca_patterns": self._patterns,
        }

    def to_schema(self, result: dict[str, Any] | None = None) -> ShadowModeRCA:
        if result is None:
            result = {}
        patterns = list(result.get("rca_patterns", self._patterns))
        raw = hashlib.sha256(
            f"{result.get('shadow_rca_count', 0)}:{result.get('rca_accuracy', 0.0)}:{patterns}".encode("utf-8")
        ).hexdigest()
        return ShadowModeRCA(
            rca_id=_gen_id("SR"),
            shadow_rca_count=int(result.get("shadow_rca_count", 0)),
            rca_accuracy=float(result.get("rca_accuracy", 0.0)),
            production_impact=0.0,
            rca_patterns=patterns,
            shadow_hash=raw,
        )
