"""executive/operational_command/convergence_mapper â?factory convergence mapping component"""

from __future__ import annotations

import hashlib
import uuid
from typing import Any, Dict

from operations.executive.operational_command.schemas import FactoryConvergenceMap


class FactoryConvergenceMapper:
    """Maps factory convergence patterns."""

    def run(self, data: Any | None = None) -> dict:
        payload = data if isinstance(data, dict) else {}
        converging_factories = max(0, int(payload.get("converging_factories", 0)))
        divergence_score = max(0.0, min(1.0, float(payload.get("divergence_score", 0.0))))
        convergence_timeline = payload.get("convergence_timeline", [])

        raw = f"{converging_factories}:{divergence_score}:{','.join(convergence_timeline)}"
        convergence_map_hash = hashlib.sha256(raw.encode()).hexdigest()

        map_id = f"EOC-FC-{uuid.uuid4().hex[:8]}"

        return {
            "map_id": map_id,
            "converging_factories": converging_factories,
            "divergence_score": divergence_score,
            "convergence_timeline": list(convergence_timeline),
            "convergence_map_hash": convergence_map_hash,
        }

    def to_schema(self, result: dict) -> FactoryConvergenceMap:
        return FactoryConvergenceMap(**result)
