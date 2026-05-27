from __future__ import annotations

import hashlib
from typing import Any

from metacivilization.governance.schemas import TranscendentTreatyOrchestration


class TranscendentTreatyOrchestrationEngine:
    """Orchestrates transcendent treaty operations between civilizations.

    Uses SHA-256 to hash treaty content including participating civilizations
    and transcendent clauses, enabling cryptographically verifiable treaty
    provenance.
    """

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data = data or {}

    def orchestrate(self) -> dict[str, Any]:
        civilizations = self._data.get("participating_civilizations", [])
        clauses = self._data.get("transcendent_clauses", [])
        depth = self._data.get("orchestration_depth", len(clauses))
        treaty_hash = self._hash_treaty(civilizations, clauses)
        score = self._data.get(
            "treaty_transcendence_score",
            self._compute_transcendence_score(civilizations, clauses),
        )
        return {
            "participating_civilizations": civilizations,
            "transcendent_clauses": clauses,
            "orchestration_depth": int(depth),
            "treaty_transcendence_score": float(score),
            "treaty_hash": treaty_hash,
        }

    def _hash_treaty(self, civilizations: list[str], clauses: list[str]) -> str:
        content = "|".join(sorted(civilizations)) + "||" + "||".join(c for c in clauses)
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    def _compute_transcendence_score(self, civilizations: list[str], clauses: list[str]) -> float:
        base = 0.3
        civ_bonus = min(0.5, len(civilizations) * 0.05)
        clause_bonus = min(0.3, len(clauses) * 0.1)
        return min(1.0, base + civ_bonus + clause_bonus)

    def to_schema(self, result: dict[str, Any]) -> TranscendentTreatyOrchestration:
        return TranscendentTreatyOrchestration(
            participating_civilizations=result["participating_civilizations"],
            transcendent_clauses=result["transcendent_clauses"],
            orchestration_depth=result["orchestration_depth"],
            treaty_transcendence_score=result["treaty_transcendence_score"],
        )
