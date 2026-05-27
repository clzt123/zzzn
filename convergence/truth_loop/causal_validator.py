from __future__ import annotations

import hashlib
from datetime import datetime
from typing import Any

from .schemas import LongHorizonCausalValidation


class LongHorizonCausalValidator:
    """Validates causal hypotheses for the truth loop."""

    def __init__(self) -> None:
        self._causal_hypotheses: int = 0
        self._validated_hypotheses: int = 0
        self._validation_confidence: float = 0.0
        self._causal_hash_chain: str = ""
        self._horizon_days: float = 0.0

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}
        self._causal_hypotheses = data.get("causal_hypotheses", 0)
        self._validated_hypotheses = data.get("validated_hypotheses", 0)
        self._horizon_days = data.get("horizon_days", 0.0)

        if self._causal_hypotheses > 0:
            self._validation_confidence = self._validated_hypotheses / self._causal_hypotheses
        else:
            self._validation_confidence = data.get("validation_confidence", 0.0)

        raw = f"{self._causal_hypotheses}:{self._validated_hypotheses}:{self._validation_confidence}:{self._horizon_days}"
        self._causal_hash_chain = hashlib.sha256(raw.encode()).hexdigest()

        return {
            "causal_hypotheses": self._causal_hypotheses,
            "validated_hypotheses": self._validated_hypotheses,
            "validation_confidence": self._validation_confidence,
            "causal_hash_chain": self._causal_hash_chain,
            "horizon_days": self._horizon_days,
        }

    def to_schema(self, result: dict[str, Any]) -> LongHorizonCausalValidation:
        return LongHorizonCausalValidation(
            causal_hypotheses=result.get("causal_hypotheses", 0),
            validated_hypotheses=result.get("validated_hypotheses", 0),
            validation_confidence=result.get("validation_confidence", 0.0),
            causal_hash_chain=result.get("causal_hash_chain", ""),
            horizon_days=result.get("horizon_days", 0.0),
        )
