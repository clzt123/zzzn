"""continuum/governance/continuity_scorer.py — Multi-dimensional civilization continuity scoring engine."""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any

from continuum.governance.schemas import CivilizationContinuityScore, PREFIX


class CivilizationContinuityScorer:
    """Multi-dimensional scoring of civilization continuity across governance axes.

    Computes governance, institutional, cultural, and overall continuity scores
    from provided data or derives them from constituent inputs.
    """

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data: dict[str, Any] = data or {}
        self._result: dict[str, Any] = {}

    def process(self) -> dict[str, Any]:
        """Process continuity scoring data and return results."""
        governance_continuity: float = self._data.get("governance_continuity", 0.85)
        institutional_continuity: float = self._data.get("institutional_continuity", 0.80)
        cultural_continuity: float = self._data.get("cultural_continuity", 0.78)

        overall_continuity: float = self._data.get(
            "overall_continuity",
            round(
                (governance_continuity * 0.4)
                + (institutional_continuity * 0.35)
                + (cultural_continuity * 0.25),
                4,
            ),
        )

        score_hash_input: str = "|".join(
            [
                f"{governance_continuity:.4f}",
                f"{institutional_continuity:.4f}",
                f"{cultural_continuity:.4f}",
                f"{overall_continuity:.4f}",
            ]
        )
        score_hash: str = hashlib.sha256(score_hash_input.encode("utf-8")).hexdigest()

        self._result = {
            "governance_continuity": round(governance_continuity, 4),
            "institutional_continuity": round(institutional_continuity, 4),
            "cultural_continuity": round(cultural_continuity, 4),
            "overall_continuity": round(overall_continuity, 4),
            "score_hash": score_hash,
            "scored_at": datetime.utcnow(),
        }
        return self._result

    def to_schema(
        self, result: dict[str, Any] | None = None
    ) -> CivilizationContinuityScore:
        """Convert processing results to a CivilizationContinuityScore schema instance."""
        r: dict[str, Any] = result if result is not None else self._result
        return CivilizationContinuityScore(
            governance_continuity=r.get("governance_continuity", 0.0),
            institutional_continuity=r.get("institutional_continuity", 0.0),
            cultural_continuity=r.get("cultural_continuity", 0.0),
            overall_continuity=r.get("overall_continuity", 0.0),
        )
