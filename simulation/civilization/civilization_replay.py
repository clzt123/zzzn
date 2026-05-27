"""simulation/civilization/civilization_replay — civilization replay engine"""

from __future__ import annotations

import hashlib
import json
import uuid

from simulation.civilization.schemas import CivilizationReplay


class CivilizationReplayEngine:
    """Replays civilization state for deterministic verification using SHA-256 hashing."""

    def replay(self, data: dict | None = None, seed: int = 42) -> dict:
        data = data or {}

        scenario_name = data.get("scenario_name", "default")
        state_snapshot = data.get("state", {})
        state_json = json.dumps(state_snapshot, sort_keys=True, default=str)

        state_hash = hashlib.sha256(state_json.encode("utf-8")).hexdigest()

        manifest_data = {
            "scenario": scenario_name,
            "seed": seed,
            "state_hash": state_hash,
        }
        manifest_json = json.dumps(manifest_data, sort_keys=True)
        manifest_hash = hashlib.sha256(manifest_json.encode("utf-8")).hexdigest()

        fidelity = data.get("fidelity", 100.0)

        return {
            "scenario_name": scenario_name,
            "civilization_state_snapshot": state_json,
            "replay_seed": seed,
            "deterministic_hash": state_hash,
            "immutable_manifest": manifest_hash,
            "replay_fidelity_pct": float(fidelity),
        }

    def to_schema(self, result: dict) -> CivilizationReplay:
        return CivilizationReplay(
            replay_id=f"SIMC-CR-{uuid.uuid4().hex[:8]}",
            scenario_name=result["scenario_name"],
            civilization_state_snapshot=result["civilization_state_snapshot"],
            replay_seed=result["replay_seed"],
            deterministic_hash=result["deterministic_hash"],
            immutable_manifest=result["immutable_manifest"],
            replay_fidelity_pct=result["replay_fidelity_pct"],
        )
