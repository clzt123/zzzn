from __future__ import annotations

import hashlib
from typing import Any, Optional

from .schemas import CrossFactoryPattern


class CrossFactoryPatternPropagator:
    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        src = data or {}
        source_factories: list[str] = list(src.get("source_factories", []))
        target_factories: list[str] = list(src.get("target_factories", []))
        pattern_signature = str(src.get("pattern_signature", ""))
        raw_conf = float(src.get("propagation_confidence", 0.0))
        propagation_confidence = max(0.0, min(1.0, raw_conf))

        hash_input = "|".join([
            ",".join(sorted(source_factories)),
            ",".join(sorted(target_factories)),
            pattern_signature,
            str(round(propagation_confidence, 4)),
        ])
        pattern_hash = hashlib.sha256(hash_input.encode()).hexdigest()

        return {
            "source_factories": source_factories,
            "target_factories": target_factories,
            "pattern_signature": pattern_signature,
            "propagation_confidence": round(propagation_confidence, 4),
            "pattern_hash": pattern_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> CrossFactoryPattern:
        return CrossFactoryPattern(
            source_factories=result.get("source_factories", []),
            target_factories=result.get("target_factories", []),
            pattern_signature=result.get("pattern_signature", ""),
            propagation_confidence=result.get("propagation_confidence", 0.0),
            pattern_hash=result.get("pattern_hash", ""),
        )
