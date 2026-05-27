from __future__ import annotations

import hashlib
from typing import Any

from constitutional.metagovernance.schemas import ConstitutionalTranscendence


DEFAULT_TRANSCENDENCE_STAGES: list[str] = [
    "Formation",
    "Codification",
    "Interpretation",
    "Transcendence",
    "Universalization",
    "Singularity",
]


class ConstitutionalTranscendenceEngine:
    """Engine for constitutional transcendence analysis with SHA-256 hashing.

    Models transcendence stages through SHA-256 content-addressed hashing,
    tracking progression, computing progress metrics, and verifying integrity
    via cryptographic chain hashing of the full transcendence sequence.
    """

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self.data = data if data is not None else {}

    def assess(self) -> dict[str, Any]:
        stages: list[str] = self.data.get(
            "stages", list(DEFAULT_TRANSCENDENCE_STAGES)
        )
        current_stage_raw: int = self.data.get("current_stage", 0)

        if not stages:
            return {
                "transcendence_stages": [],
                "current_stage": 0,
                "transcendence_progress": 0.0,
                "transcendence_integrity": 0.0,
            }

        # SHA-256 hash each stage for content addressing
        hashed_stages: list[str] = [
            hashlib.sha256(stage.encode("utf-8")).hexdigest()
            for stage in stages
        ]

        current_stage = max(0, min(current_stage_raw, len(hashed_stages) - 1))
        transcendence_progress = round(
            (current_stage + 1) / max(len(hashed_stages), 1), 4
        )

        # Integrity: chain-hash all hashed stages together for continuity verification
        chain = hashlib.sha256()
        for hs in hashed_stages:
            chain.update(hs.encode("utf-8"))
        full_chain_hash = chain.hexdigest()

        integrity_scores: list[float] = []
        for hs in hashed_stages:
            sub = hashlib.sha256(
                (full_chain_hash + hs).encode("utf-8")
            ).hexdigest()
            match_bits = sum(
                1 for a, b in zip(full_chain_hash, sub) if a == b
            )
            integrity_scores.append(match_bits / 64.0)

        transcendence_integrity = round(
            sum(integrity_scores) / max(len(integrity_scores), 1), 4
        )

        return {
            "transcendence_stages": hashed_stages,
            "current_stage": current_stage,
            "transcendence_progress": transcendence_progress,
            "transcendence_integrity": transcendence_integrity,
        }

    def to_schema(
        self, result: dict[str, Any]
    ) -> ConstitutionalTranscendence:
        return ConstitutionalTranscendence(**result)
