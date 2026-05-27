from __future__ import annotations

import hashlib
from typing import Any, Optional

from .schemas import SwarmReliabilityOptimization


class SwarmReliabilityOptimizer:
    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        src = data or {}
        raw_reliabilities: list[float] = list(src.get("factory_reliabilities", []))
        factory_reliabilities = [
            round(max(0.0, min(1.0, float(r))), 4) for r in raw_reliabilities
        ]

        # swarm_reliability as mean of factory reliabilities
        if factory_reliabilities:
            swarm_reliability = round(sum(factory_reliabilities) / len(factory_reliabilities), 4)
        else:
            swarm_reliability = 0.0

        raw_gain = float(src.get("optimization_gain", 0.0))
        if raw_gain == 0.0 and swarm_reliability > 0.0:
            # Compute gain as improvement over base (assume base=0.5 if swarm > 0.5)
            base = 0.5
            optimization_gain = round(max(0.0, min(1.0, swarm_reliability - base)), 4)
        else:
            optimization_gain = round(max(0.0, min(1.0, raw_gain)), 4)

        hash_input = "|".join([
            ",".join(str(r) for r in factory_reliabilities),
            str(round(swarm_reliability, 4)),
            str(round(optimization_gain, 4)),
        ])
        optimization_hash = hashlib.sha256(hash_input.encode()).hexdigest()

        return {
            "factory_reliabilities": factory_reliabilities,
            "swarm_reliability": round(swarm_reliability, 4),
            "optimization_gain": round(optimization_gain, 4),
            "optimization_hash": optimization_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> SwarmReliabilityOptimization:
        return SwarmReliabilityOptimization(
            factory_reliabilities=result.get("factory_reliabilities", []),
            swarm_reliability=result.get("swarm_reliability", 0.0),
            optimization_gain=result.get("optimization_gain", 0.0),
            optimization_hash=result.get("optimization_hash", ""),
        )
