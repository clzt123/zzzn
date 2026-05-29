from __future__ import annotations

import hashlib
from datetime import datetime
from typing import Any, Dict

from .schemas import RealityFidelityScoring


class RealityFidelityScorer:
    """Scores overall replay fidelity."""

    def run(self, data: Dict[str, Any] | None = None) -> Dict[str, Any]:
        data = data or {}
        production_fidelity = data.get("production_fidelity", 0.9)
        decision_fidelity = data.get("decision_fidelity", 0.9)
        replay_fidelity_score = data.get("replay_fidelity_score", 0.9)

        overall = (production_fidelity + decision_fidelity + replay_fidelity_score) / 3.0

        hasher = hashlib.sha256()
        hasher.update(f"{production_fidelity:.6f}|{decision_fidelity:.6f}|{replay_fidelity_score:.6f}".encode("utf-8"))
        fidelity_hash = hasher.hexdigest()

        return {
            "overall_fidelity": round(overall, 4),
            "production_fidelity": production_fidelity,
            "decision_fidelity": decision_fidelity,
            "replay_fidelity_score": replay_fidelity_score,
            "fidelity_hash": fidelity_hash,
        }

    def to_schema(self, result: Dict[str, Any]) -> RealityFidelityScoring:
        return RealityFidelityScoring(
            scoring_id=f"SRR-RF-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{_short_uuid()}",
            overall_fidelity=result.get("overall_fidelity", 0.0),
            production_fidelity=result.get("production_fidelity", 0.0),
            decision_fidelity=result.get("decision_fidelity", 0.0),
            replay_fidelity_score=result.get("replay_fidelity_score", 0.0),
            fidelity_hash=result.get("fidelity_hash", ""),
        )


def _short_uuid() -> str:
    import uuid
    return uuid.uuid4().hex[:8]
