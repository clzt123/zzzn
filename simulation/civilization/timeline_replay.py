"""simulation/civilization/timeline_replay — civilization timeline replay engine"""

from __future__ import annotations

import hashlib
import json
import uuid

from simulation.civilization.schemas import CivilizationTimelineReplay


class CivilizationTimelineReplayer:
    """Replays civilization timeline with integrity hashing and divergence tracking."""

    def replay(self, data: dict | None = None, seed: int = 42) -> dict:
        data = data or {}

        start_epoch = data.get("start_epoch", "0001-01-01")
        end_epoch = data.get("end_epoch", "9999-12-31")

        timeline_events = data.get("events", [])
        if not timeline_events:
            timeline_events = [
                {"epoch": "ancient", "event": "agricultural_revolution", "impact": 0.9},
                {"epoch": "classical", "event": "philosophy_emergence", "impact": 0.8},
                {"epoch": "medieval", "event": "feudal_structure", "impact": 0.6},
                {"epoch": "renaissance", "event": "scientific_method", "impact": 0.95},
                {"epoch": "industrial", "event": "industrial_revolution", "impact": 0.9},
            ]

        branching_points = int(data.get("branching_points", 0))
        if branching_points == 0:
            branching_points = len(timeline_events)

        divergence = float(data.get("divergence", 0.15))

        hash_input = json.dumps(
            {"start": start_epoch, "end": end_epoch, "events": timeline_events, "seed": seed},
            sort_keys=True,
            default=str,
        )
        integrity_hash = hashlib.sha256(hash_input.encode("utf-8")).hexdigest()

        return {
            "start_epoch": start_epoch,
            "end_epoch": end_epoch,
            "timeline_events": timeline_events,
            "timeline_integrity_hash": integrity_hash,
            "branching_points": branching_points,
            "divergence_index": divergence,
        }

    def to_schema(self, result: dict) -> CivilizationTimelineReplay:
        return CivilizationTimelineReplay(
            timeline_id=f"SIMC-TL-{uuid.uuid4().hex[:8]}",
            start_epoch=result["start_epoch"],
            end_epoch=result["end_epoch"],
            timeline_events=result["timeline_events"],
            timeline_integrity_hash=result["timeline_integrity_hash"],
            branching_points=result["branching_points"],
            divergence_index=result["divergence_index"],
        )
