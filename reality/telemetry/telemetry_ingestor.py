from __future__ import annotations

import uuid
from typing import Any

from .schemas import PREFIX, TelemetryIngestion


class TelemetryIngestor:
    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}
        source_streams: list[str] = data.get("source_streams", [])
        ingestion_rate: float = data.get("ingestion_rate", 0.5)
        batch_size: int = data.get("batch_size", 100)
        data_freshness_ms: float = data.get("data_freshness_ms", 50.0)

        return {
            "source_streams": source_streams,
            "ingestion_rate": ingestion_rate,
            "batch_size": batch_size,
            "data_freshness_ms": data_freshness_ms,
        }

    def to_schema(self, result: dict[str, Any]) -> TelemetryIngestion:
        return TelemetryIngestion(
            source_streams=result.get("source_streams", []),
            ingestion_rate=result.get("ingestion_rate", 0.0),
            batch_size=result.get("batch_size", 0),
            data_freshness_ms=result.get("data_freshness_ms", 0.0),
        )
