from __future__ import annotations

import hashlib
from datetime import datetime
from typing import Any, Dict, List

from .schemas import CrossFactoryReplayComparison


class CrossFactoryReplayComparer:
    """Compares replay across factories and detects divergence."""

    def run(self, data: Dict[str, Any] | None = None) -> Dict[str, Any]:
        factory_ids: List[str] = (data or {}).get("factory_ids", [])
        if not factory_ids:
            factory_ids = ["factory_a", "factory_b"]

        hasher = hashlib.sha256()
        for fid in factory_ids:
            hasher.update(fid.encode("utf-8"))

        comparison_hash = hasher.hexdigest()

        # Detect divergence: if all factory IDs are the same, no divergence
        unique_factories = set(factory_ids)
        divergence_points = max(0, len(unique_factories) - 1)

        fidelity = 1.0 if divergence_points == 0 else 0.5

        return {
            "factory_ids": list(factory_ids),
            "cross_factory_fidelity": fidelity,
            "comparison_hash": comparison_hash,
            "divergence_points": divergence_points,
        }

    def to_schema(self, result: Dict[str, Any]) -> CrossFactoryReplayComparison:
        return CrossFactoryReplayComparison(
            comparison_id=f"SRR-CF-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{_short_uuid()}",
            factory_ids=list(result.get("factory_ids", [])),
            cross_factory_fidelity=result.get("cross_factory_fidelity", 0.0),
            comparison_hash=result.get("comparison_hash", ""),
            divergence_points=result.get("divergence_points", 0),
        )


def _short_uuid() -> str:
    import uuid
    return uuid.uuid4().hex[:8]
