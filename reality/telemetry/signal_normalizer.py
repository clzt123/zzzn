from __future__ import annotations

import hashlib
import json
from typing import Any

from .schemas import SignalNormalization


class SignalNormalizer:
    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}
        raw_signals: list[str] = data.get("raw_signals", [])
        raw_signal_count: int = len(raw_signals)

        normalized_signals: list[str] = []
        hash_input_parts: list[str] = []
        for signal in raw_signals:
            norm = signal.strip().lower()
            normalized_signals.append(norm)
            hash_input_parts.append(norm)

        combined = json.dumps(hash_input_parts, sort_keys=True)
        signal_hash: str = hashlib.sha256(combined.encode("utf-8")).hexdigest()

        normalization_confidence: float = 1.0 if raw_signal_count > 0 else 0.0

        return {
            "raw_signal_count": raw_signal_count,
            "normalized_signals": normalized_signals,
            "normalization_confidence": normalization_confidence,
            "signal_hash": signal_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> SignalNormalization:
        return SignalNormalization(
            raw_signal_count=result.get("raw_signal_count", 0),
            normalized_signals=result.get("normalized_signals", []),
            normalization_confidence=result.get("normalization_confidence", 0.0),
            signal_hash=result.get("signal_hash", ""),
        )
