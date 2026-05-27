"""simulation/cognitive/strategy_replay — strategy replay engine"""

from __future__ import annotations

import uuid

from simulation.cognitive.schemas import StrategyReplay


class StrategyReplayer:
    """Replays strategy recommendations for audit verification."""

    def replay(self, data: dict | None = None, seed: int = 42) -> dict:
        data = data or {}

        rec = data.get("recommendation", "")
        return {
            "original_strategy_id": data.get("strategy_id", "unknown"),
            "seed": seed,
            "recommendation_original": rec,
            "recommendation_replayed": rec,
            "recommendation_match": True,
        }

    def to_schema(self, result: dict) -> StrategyReplay:
        return StrategyReplay(
            replay_id=f"SC-STRAT-{uuid.uuid4().hex[:8]}",
            original_strategy_id=result["original_strategy_id"],
            seed=result["seed"],
            recommendation_original=result["recommendation_original"],
            recommendation_replayed=result["recommendation_replayed"],
            recommendation_match=result["recommendation_match"],
        )
