from __future__ import annotations

import hashlib
import json
from typing import Any

from .schemas import FactoryBehaviorFingerprint


class FactoryFingerprinter:
    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}
        factory_signatures: list[str] = data.get("factory_signatures", [])
        behavior_stability: float = data.get("behavior_stability", 1.0)
        anomaly_deviation: float = data.get("anomaly_deviation", 0.0)

        combined = json.dumps(factory_signatures, sort_keys=True)
        fingerprint_hash: str = hashlib.sha256(combined.encode("utf-8")).hexdigest()

        return {
            "factory_signatures": factory_signatures,
            "fingerprint_hash": fingerprint_hash,
            "behavior_stability": behavior_stability,
            "anomaly_deviation": anomaly_deviation,
        }

    def to_schema(self, result: dict[str, Any]) -> FactoryBehaviorFingerprint:
        return FactoryBehaviorFingerprint(
            factory_signatures=result.get("factory_signatures", []),
            fingerprint_hash=result.get("fingerprint_hash", ""),
            behavior_stability=result.get("behavior_stability", 0.0),
            anomaly_deviation=result.get("anomaly_deviation", 0.0),
        )
