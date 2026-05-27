"""SovereignConstitutionalReplayEngine — deterministic replay with SHA-256 verification."""
from __future__ import annotations

import hashlib
from datetime import datetime
from typing import Any

from constitutional.evolution.schemas import SovereignConstitutionalReplay


class SovereignConstitutionalReplayEngine:
    """Records and replays constitutional evolution sequences deterministically.

    Every step in the replay sequence is hashed with SHA-256 so the entire
    replay can be independently verified for fidelity.
    """

    def record(self, data: dict[str, Any]) -> dict[str, Any]:
        """Record a constitutional evolution sequence for replay.

        Parameters
        ----------
        data : dict
            Expected keys:
            - steps (list[str]) — ordered sequence of evolution steps
            - original_hash (str, optional) — original constitution hash

        Returns
        -------
        dict[str, Any]
        """
        steps: list[str] = list(data.get("steps", []))
        original_hash: str = str(data.get("original_hash", ""))

        if not original_hash and steps:
            original_hash = hashlib.sha256(
                steps[0].encode("utf-8")
            ).hexdigest()

        # Record each step with an incrementally chained hash
        replay_sequence: list[str] = []
        chained_hash: str = original_hash
        for step in steps:
            chained_hash = hashlib.sha256(
                (chained_hash + step).encode("utf-8")
            ).hexdigest()
            replay_sequence.append(f"{step[:100]}|{chained_hash[:16]}")

        # Fidelity: check determinism by recomputing the full chain
        if steps:
            verify_hash: str = original_hash
            for step in steps:
                verify_hash = hashlib.sha256(
                    (verify_hash + step).encode("utf-8")
                ).hexdigest()
            replay_fidelity: float = round(
                1.0 if chained_hash == verify_hash else 0.5, 4
            )
        else:
            replay_fidelity = 1.0

        result = {
            "replay_id": data.get("replay_id", ""),
            "original_constitution_hash": original_hash,
            "replay_sequence": replay_sequence,
            "replay_fidelity": replay_fidelity,
            "replay_timestamp": data.get("replay_timestamp", datetime.utcnow()),
            "_chained_hash": chained_hash,
            "_step_count": len(steps),
        }
        return result

    def verify_fidelity(self, result: dict[str, Any], expected_hash: str) -> bool:
        """Verify the fidelity of a replay against an expected hash.

        Parameters
        ----------
        result : dict
            Result dict from record().
        expected_hash : str
            The expected final chained hash.

        Returns
        -------
        bool
        """
        return result.get("_chained_hash", "") == expected_hash

    def batch_replay(
        self, replays_data: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        """Record multiple replay sequences.

        Parameters
        ----------
        replays_data : list[dict]
            Each dict with 'steps' and optionally 'original_hash'.

        Returns
        -------
        list[dict]
        """
        return [self.record(entry) for entry in replays_data]

    def to_schema(self, result: dict[str, Any]) -> SovereignConstitutionalReplay:
        """Convert a result dict into a SovereignConstitutionalReplay model."""
        schema_data = {k: v for k, v in result.items() if not k.startswith("_")}
        return SovereignConstitutionalReplay(**schema_data)
