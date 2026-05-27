from __future__ import annotations

import hashlib
from typing import Any

from .schemas import LiveAnomalyStream


class LiveAnomalyDetector:
    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}
        anomaly_types: list[str] = data.get("anomaly_types", [])
        anomaly_count: int = data.get("anomaly_count", len(anomaly_types))
        stream_integrity: float = data.get("stream_integrity", 1.0)

        if anomaly_count == 0 and len(anomaly_types) > 0:
            anomaly_count = len(anomaly_types)

        last_anomaly_hash: str = ""
        if anomaly_types:
            last_anomaly: str = anomaly_types[-1]
            last_anomaly_hash = hashlib.sha256(last_anomaly.encode("utf-8")).hexdigest()

        return {
            "anomaly_count": anomaly_count,
            "anomaly_types": anomaly_types,
            "stream_integrity": stream_integrity,
            "last_anomaly_hash": last_anomaly_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> LiveAnomalyStream:
        return LiveAnomalyStream(
            anomaly_count=result.get("anomaly_count", 0),
            anomaly_types=result.get("anomaly_types", []),
            stream_integrity=result.get("stream_integrity", 0.0),
            last_anomaly_hash=result.get("last_anomaly_hash", ""),
        )
