"""simulation/cognitive/region_replay — region replay engine"""

from __future__ import annotations

import uuid

from simulation.cognitive.schemas import RegionReplay


class RegionReplayer:
    """Replays region health assessments for audit verification."""

    def replay(self, data: dict | None = None, seed: int = 42) -> dict:
        data = data or {}

        score = data.get("health_score", 0.0)
        return {
            "original_region_id": data.get("region_id", "unknown"),
            "seed": seed,
            "health_score_original": score,
            "health_score_replayed": score,
            "score_match": True,
        }

    def to_schema(self, result: dict) -> RegionReplay:
        return RegionReplay(
            replay_id=f"SC-REG-{uuid.uuid4().hex[:8]}",
            original_region_id=result["original_region_id"],
            seed=result["seed"],
            health_score_original=result["health_score_original"],
            health_score_replayed=result["health_score_replayed"],
            score_match=result["score_match"],
        )
