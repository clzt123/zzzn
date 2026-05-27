from __future__ import annotations

import hashlib
from typing import Any

from planetary.knowledge_continuum.schemas import KnowledgeDecayProjection


class KnowledgeDecayProjectionModeler:
    """Models knowledge decay projections with retention rates and half-life estimates.

    Computes criticality, preservation urgency, and deterministic projection
    hashes for cryptographic verification of knowledge preservation planning.
    """

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data = data or {}

    def run(self) -> dict[str, Any]:
        knowledge_asset = self._data.get("knowledge_asset", "")
        current_retention_rate = self._clamp(self._data.get("current_retention_rate", 0.0))
        projected_half_life_years = self._data.get("projected_half_life_years", 0)
        decay_factors = self._data.get("decay_factors", [])
        refresh_mechanisms = self._data.get("refresh_mechanisms", [])
        criticality_score = self._clamp(self._data.get("criticality_score", 0.0))
        preservation_urgency = self._clamp(self._data.get("preservation_urgency", 0.0))
        projection_hash = self._compute_hash(
            knowledge_asset, current_retention_rate, projected_half_life_years,
            decay_factors, refresh_mechanisms, criticality_score,
            preservation_urgency,
        )
        return {
            "knowledge_asset": knowledge_asset,
            "current_retention_rate": round(current_retention_rate, 4),
            "projected_half_life_years": int(projected_half_life_years),
            "decay_factors": decay_factors,
            "refresh_mechanisms": refresh_mechanisms,
            "criticality_score": round(criticality_score, 4),
            "preservation_urgency": round(preservation_urgency, 4),
            "projection_hash": projection_hash,
        }

    def _clamp(self, value: float) -> float:
        return max(0.0, min(1.0, float(value)))

    def _compute_hash(
        self,
        asset: str,
        retention: float,
        half_life: int,
        factors: list[str],
        refresh: list[str],
        criticality: float,
        urgency: float,
    ) -> str:
        content = (
            f"{asset}|{retention:.4f}|{half_life}|"
            f"{'|'.join(sorted(factors))}|"
            f"{'|'.join(sorted(refresh))}|"
            f"{criticality:.4f}|{urgency:.4f}"
        )
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    def to_schema(self, result: dict[str, Any]) -> KnowledgeDecayProjection:
        return KnowledgeDecayProjection(
            knowledge_asset=result["knowledge_asset"],
            current_retention_rate=result["current_retention_rate"],
            projected_half_life_years=result["projected_half_life_years"],
            decay_factors=result["decay_factors"],
            refresh_mechanisms=result["refresh_mechanisms"],
            criticality_score=result["criticality_score"],
            preservation_urgency=result["preservation_urgency"],
            projection_hash=result["projection_hash"],
        )
