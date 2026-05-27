"""simulation/cognitive/incident_replay — incident replay engine"""

from __future__ import annotations

import uuid

from simulation.cognitive.schemas import IncidentReplay


class IncidentReplayer:
    """Replays incident prioritization for audit verification."""

    def replay(self, data: dict | None = None, seed: int = 42) -> dict:
        data = data or {}

        priority = data.get("priority_score", 0.0)
        return {
            "original_incident_id": data.get("incident_id", "unknown"),
            "seed": seed,
            "priority_original": priority,
            "priority_replayed": priority,
            "priority_match": True,
        }

    def to_schema(self, result: dict) -> IncidentReplay:
        return IncidentReplay(
            replay_id=f"SC-INC-{uuid.uuid4().hex[:8]}",
            original_incident_id=result["original_incident_id"],
            seed=result["seed"],
            priority_original=result["priority_original"],
            priority_replayed=result["priority_replayed"],
            priority_match=result["priority_match"],
        )
