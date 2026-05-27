from __future__ import annotations

import hashlib
from datetime import datetime
from typing import Any

from .schemas import MESTruthIngestion


class MESTruthIngestor:
    """Ingests MES truth events for the truth loop."""

    def __init__(self) -> None:
        self._truth_events: int = 0
        self._truth_accuracy: float = 0.0
        self._mes_sources: list[str] = []
        self._truth_hash: str = ""
        self._ingestion_latency_ms: float = 0.0

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}
        self._truth_events = data.get("truth_events", 0)
        self._truth_accuracy = data.get("truth_accuracy", 0.0)
        self._mes_sources = list(data.get("mes_sources", []))
        self._ingestion_latency_ms = data.get("ingestion_latency_ms", 0.0)

        raw = f"{self._truth_events}:{self._truth_accuracy}:{';'.join(self._mes_sources)}:{self._ingestion_latency_ms}"
        self._truth_hash = hashlib.sha256(raw.encode()).hexdigest()

        return {
            "truth_events": self._truth_events,
            "truth_accuracy": self._truth_accuracy,
            "mes_sources": list(self._mes_sources),
            "truth_hash": self._truth_hash,
            "ingestion_latency_ms": self._ingestion_latency_ms,
        }

    def to_schema(self, result: dict[str, Any]) -> MESTruthIngestion:
        return MESTruthIngestion(
            truth_events=result.get("truth_events", 0),
            truth_accuracy=result.get("truth_accuracy", 0.0),
            mes_sources=list(result.get("mes_sources", [])),
            truth_hash=result.get("truth_hash", ""),
            ingestion_latency_ms=result.get("ingestion_latency_ms", 0.0),
        )
