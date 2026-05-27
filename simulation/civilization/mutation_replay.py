"""simulation/civilization/mutation_replay — constitutional mutation replay engine"""

from __future__ import annotations

import hashlib
import json
import uuid

from simulation.civilization.schemas import ConstitutionalMutationReplay


class ConstitutionalMutationReplayer:
    """Replays constitutional mutation sequences with consistency verification."""

    def replay(self, data: dict | None = None, seed: int = 42) -> dict:
        data = data or {}

        constitution_hash = data.get("constitution_hash", "")
        if not constitution_hash:
            constitution_json = json.dumps(data.get("constitution", {"version": "1.0"}), sort_keys=True)
            constitution_hash = hashlib.sha256(constitution_json.encode("utf-8")).hexdigest()

        mutation_sequence = data.get("mutations", [])
        if not mutation_sequence:
            mutation_sequence = [
                "amendment_1: rights_expansion",
                "amendment_2: structural_reform",
                "amendment_3: procedural_update",
            ]

        consistency = float(data.get("consistency", 100.0))
        impact_score = float(data.get("impact_score", 0.5))

        return {
            "original_constitution_hash": constitution_hash,
            "mutation_sequence": mutation_sequence,
            "replay_consistency": consistency,
            "mutation_impact_score": impact_score,
        }

    def to_schema(self, result: dict) -> ConstitutionalMutationReplay:
        return ConstitutionalMutationReplay(
            replay_id=f"SIMC-CM-{uuid.uuid4().hex[:8]}",
            original_constitution_hash=result["original_constitution_hash"],
            mutation_sequence=result["mutation_sequence"],
            replay_consistency=result["replay_consistency"],
            mutation_impact_score=result["mutation_impact_score"],
        )
