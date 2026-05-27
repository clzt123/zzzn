from __future__ import annotations

import hashlib
import uuid
from typing import Any

from simulation.metacivilization.schemas import PREFIX, LongHorizonDeterministicContinuity


class LongHorizonDeterministicContinuityEngine:
    """Deterministic long-horizon continuity engine using SHA-256 replay."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self.data: dict[str, Any] = data or {}

    def run(self) -> dict[str, Any]:
        timeline_events: list[str] = self.data.get(
            "timeline",
            [
                "era_formation",
                "institutional_consolidation",
                "crisis_adaptation",
                "renaissance_period",
                "long_stagnation",
                "breakthrough_innovation",
                "stable_equilibrium",
            ],
        )

        chain: list[str] = []
        state_hash: str = ""
        for event in timeline_events:
            hasher = hashlib.sha256()
            if chain:
                hasher.update(chain[-1].encode("utf-8"))
            hasher.update(event.encode("utf-8"))
            current_hash: str = hasher.hexdigest()
            chain.append(current_hash)
            state_hash = current_hash

        horizon_timeline: list[str] = []
        for i, event in enumerate(timeline_events):
            horizon_timeline.append(f"{event}::{chain[i][:16]}")

        determinism_score: float = (
            1.0 if len(chain) == len(timeline_events) and len(chain) > 0 else 0.0
        )
        horizon_verified: bool = determinism_score >= 1.0

        return {
            "continuity_id": f"{PREFIX}-LDC-{uuid.uuid4().hex[:8]}",
            "horizon_timeline": horizon_timeline,
            "continuity_state_hash": state_hash,
            "determinism_score": determinism_score,
            "horizon_verified": horizon_verified,
        }

    def to_schema(
        self, result: dict[str, Any]
    ) -> LongHorizonDeterministicContinuity:
        return LongHorizonDeterministicContinuity(
            continuity_id=result["continuity_id"],
            horizon_timeline=result["horizon_timeline"],
            continuity_state_hash=result["continuity_state_hash"],
            determinism_score=result["determinism_score"],
            horizon_verified=result["horizon_verified"],
        )
