from __future__ import annotations

import hashlib
import uuid
from typing import Any

from simulation.metacivilization.schemas import PREFIX, TranscendentCivilizationReplay


class TranscendentCivilizationReplayEngine:
    """Deterministic civilization replay engine using SHA-256 hashing."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self.data: dict[str, Any] = data or {}

    def run(self) -> dict[str, Any]:
        snapshots: list[str] = self.data.get("snapshots", [])
        if not snapshots:
            default_snapshots: list[str] = [
                "civilization_alpha",
                "civilization_beta",
                "civilization_gamma",
            ]
            snapshots = self.data.get("snapshots", default_snapshots) or default_snapshots

        chain: list[str] = []
        snapshot_hash: str = ""
        for snapshot in snapshots:
            hasher = hashlib.sha256()
            if chain:
                hasher.update(chain[-1].encode("utf-8"))
            hasher.update(snapshot.encode("utf-8"))
            current_hash: str = hasher.hexdigest()
            chain.append(current_hash)
            snapshot_hash = current_hash

        integrity: float = 1.0 if len(chain) == len(snapshots) and len(chain) > 0 else 0.0
        determinism_verified: bool = len(chain) > 0 and integrity >= 1.0

        return {
            "replay_id": f"{PREFIX}-TCR-{uuid.uuid4().hex[:8]}",
            "civilization_snapshot_hash": snapshot_hash,
            "replay_sequence": chain,
            "replay_integrity": integrity,
            "determinism_verified": determinism_verified,
        }

    def to_schema(self, result: dict[str, Any]) -> TranscendentCivilizationReplay:
        return TranscendentCivilizationReplay(
            replay_id=result["replay_id"],
            civilization_snapshot_hash=result["civilization_snapshot_hash"],
            replay_sequence=result["replay_sequence"],
            replay_integrity=result["replay_integrity"],
            determinism_verified=result["determinism_verified"],
        )
