from __future__ import annotations

import hashlib
import uuid
from typing import Any

from operations.simulation.pilot.factory_integration.schemas import MESDataIngestion


class MESDataIngestionAdapter:
    """Simulates MES data ingestion."""

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        if data is None:
            data = {}
        streams = int(data.get("mes_streams", data.get("streams", 3)))
        rate = float(data.get("ingestion_rate", data.get("rate", 500.0)))
        freshness = float(data.get("data_freshness_ms", data.get("freshness", 150.0)))
        sources = list(data.get("mes_sources", data.get("sources", [])))
        return {
            "mes_streams": max(0, streams),
            "ingestion_rate": max(0.0, rate),
            "data_freshness_ms": max(0.0, freshness),
            "mes_sources": sources,
        }

    def to_schema(self, result: dict[str, Any] | None = None) -> MESDataIngestion:
        if result is None:
            result = {}
        sources = list(result.get("mes_sources", []))
        raw_data = (
            f"{result.get('mes_streams', 0)}:{result.get('ingestion_rate', 0.0)}:"
            f"{result.get('data_freshness_ms', 0.0)}:{sources}"
        )
        ingestion_hash = hashlib.sha256(raw_data.encode("utf-8")).hexdigest()
        return MESDataIngestion(
            mes_streams=int(result.get("mes_streams", 0)),
            ingestion_rate=float(result.get("ingestion_rate", 0.0)),
            data_freshness_ms=float(result.get("data_freshness_ms", 0.0)),
            mes_sources=sources,
            ingestion_hash=ingestion_hash,
        )
