from __future__ import annotations

import hashlib
from datetime import datetime
from typing import Any, Dict, List

from .schemas import ShiftBasedIncidentReplay


class ShiftBasedIncidentReplayer:
    """Replays shift-based incidents with timeline hashing."""

    def run(self, data: Dict[str, Any] | None = None) -> Dict[str, Any]:
        snapshots: List[str] = (data or {}).get("shift_snapshots", [])
        if not snapshots:
            snapshots = ["default_shift_snapshot"]

        hasher = hashlib.sha256()
        for s in snapshots:
            hasher.update(s.encode("utf-8"))

        shift_timeline_hash = hasher.hexdigest()
        count = len(snapshots)
        fidelity = 1.0 if count > 0 else 0.0

        return {
            "shift_snapshots": list(snapshots),
            "incident_replay_fidelity": fidelity,
            "shift_timeline_hash": shift_timeline_hash,
            "shifts_replayed": count,
        }

    def to_schema(self, result: Dict[str, Any]) -> ShiftBasedIncidentReplay:
        return ShiftBasedIncidentReplay(
            replay_id=f"SRR-SI-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{_short_uuid()}",
            shift_snapshots=list(result.get("shift_snapshots", [])),
            incident_replay_fidelity=result.get("incident_replay_fidelity", 0.0),
            shift_timeline_hash=result.get("shift_timeline_hash", ""),
            shifts_replayed=result.get("shifts_replayed", 0),
        )


def _short_uuid() -> str:
    import uuid
    return uuid.uuid4().hex[:8]
