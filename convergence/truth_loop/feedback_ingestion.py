from __future__ import annotations

import hashlib
from datetime import datetime
from typing import Any

from .schemas import OperatorFeedbackIngestion


class OperatorFeedbackIngestor:
    """Ingests operator feedback for the truth loop."""

    def __init__(self) -> None:
        self._feedback_count: int = 0
        self._feedback_acceptance_rate: float = 0.0
        self._feedback_labels: list[str] = []
        self._feedback_hash: str = ""

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}
        self._feedback_count = data.get("feedback_count", 0)
        self._feedback_acceptance_rate = data.get("feedback_acceptance_rate", 0.0)
        self._feedback_labels = list(data.get("feedback_labels", []))

        raw = f"{self._feedback_count}:{self._feedback_acceptance_rate}:{';'.join(self._feedback_labels)}"
        self._feedback_hash = hashlib.sha256(raw.encode()).hexdigest()

        return {
            "feedback_count": self._feedback_count,
            "feedback_acceptance_rate": self._feedback_acceptance_rate,
            "feedback_labels": list(self._feedback_labels),
            "feedback_hash": self._feedback_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> OperatorFeedbackIngestion:
        return OperatorFeedbackIngestion(
            feedback_count=result.get("feedback_count", 0),
            feedback_acceptance_rate=result.get("feedback_acceptance_rate", 0.0),
            feedback_labels=list(result.get("feedback_labels", [])),
            feedback_hash=result.get("feedback_hash", ""),
        )
