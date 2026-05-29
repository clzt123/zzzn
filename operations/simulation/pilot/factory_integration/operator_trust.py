from __future__ import annotations

import hashlib
from typing import Any

from operations.simulation.pilot.factory_integration.schemas import PREFIX, _gen_id, _sha256, OperatorTrustMetrics


class OperatorTrustScorer:
    """Computes operator trust score from acceptance and intervention rates."""

    def __init__(self) -> None:
        self._acceptance: float = 0.0
        self._override: float = 0.0
        self._timeline: list[str] = []

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        if data is None:
            data = {}
        acceptance = float(data.get("intervention_acceptance", data.get("acceptance", 0.80)))
        override = float(data.get("false_override_rate", data.get("override", 0.10)))
        self._acceptance = max(0.0, min(1.0, acceptance))
        self._override = max(0.0, min(1.0, override))
        self._timeline = list(data.get("trust_timeline", data.get("timeline", [])))
        trust_score = round(self._acceptance * (1.0 - self._override), 4)
        return {
            "trust_score": trust_score,
            "intervention_acceptance": self._acceptance,
            "false_override_rate": self._override,
            "trust_timeline": self._timeline,
        }

    def to_schema(self, result: dict[str, Any] | None = None) -> OperatorTrustMetrics:
        if result is None:
            result = {}
        timeline = list(result.get("trust_timeline", []))
        raw = hashlib.sha256(
            f"{result.get('trust_score', 0.0)}:{result.get('intervention_acceptance', 0.0)}:{result.get('false_override_rate', 0.0)}:{timeline}".encode("utf-8")
        ).hexdigest()
        return OperatorTrustMetrics(
            trust_id=_gen_id("OT"),
            trust_score=float(result.get("trust_score", 0.0)),
            intervention_acceptance=float(result.get("intervention_acceptance", 0.0)),
            false_override_rate=float(result.get("false_override_rate", 0.0)),
            trust_timeline=timeline,
            trust_hash=raw,
        )
