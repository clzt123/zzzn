from __future__ import annotations

import hashlib
from typing import Any

from planetary.knowledge_continuum.schemas import FederatedSemanticEvolution


class FederatedSemanticEvolutionTracker:
    """Tracks federated semantic evolution across multiple federations.

    Detects semantic drift, measures convergence, and produces
    deterministic evolution hashes for cryptographic verification.
    """

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data = data or {}

    def run(self) -> dict[str, Any]:
        semantic_domain = self._data.get("semantic_domain", "")
        evolution_round = self._data.get("evolution_round", 0)
        participating_federations = self._data.get("participating_federations", [])
        semantic_drift_detected = self._data.get("semantic_drift_detected", False)
        drift_magnitude = self._clamp(self._data.get("drift_magnitude", 0.0))
        convergence_score = self._clamp(self._data.get(
            "convergence_score",
            self._compute_convergence(participating_federations, evolution_round),
        ))
        merged_ontology_version = self._data.get("merged_ontology_version", "")
        evolution_hash = self._compute_hash(
            semantic_domain, evolution_round, participating_federations,
            semantic_drift_detected, drift_magnitude, convergence_score,
            merged_ontology_version,
        )
        return {
            "semantic_domain": semantic_domain,
            "evolution_round": int(evolution_round),
            "participating_federations": participating_federations,
            "semantic_drift_detected": bool(semantic_drift_detected),
            "drift_magnitude": round(drift_magnitude, 4),
            "convergence_score": round(convergence_score, 4),
            "merged_ontology_version": merged_ontology_version,
            "evolution_hash": evolution_hash,
        }

    def _clamp(self, value: float) -> float:
        return max(0.0, min(1.0, float(value)))

    def _compute_convergence(
        self, federations: list[str], round_num: int
    ) -> float:
        if not federations or round_num == 0:
            return 0.0
        base = 0.3
        fed_bonus = min(0.4, len(federations) * 0.08)
        round_bonus = min(0.3, round_num * 0.02)
        return base + fed_bonus + round_bonus

    def _compute_hash(
        self,
        domain: str,
        round_num: int,
        federations: list[str],
        drift_detected: bool,
        drift_magnitude: float,
        convergence_score: float,
        ontology_version: str,
    ) -> str:
        content = (
            f"{domain}|{round_num}|"
            f"{'|'.join(sorted(federations))}|"
            f"{drift_detected}|{drift_magnitude:.4f}|"
            f"{convergence_score:.4f}|{ontology_version}"
        )
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    def to_schema(self, result: dict[str, Any]) -> FederatedSemanticEvolution:
        return FederatedSemanticEvolution(
            semantic_domain=result["semantic_domain"],
            evolution_round=result["evolution_round"],
            participating_federations=result["participating_federations"],
            semantic_drift_detected=result["semantic_drift_detected"],
            drift_magnitude=result["drift_magnitude"],
            convergence_score=result["convergence_score"],
            merged_ontology_version=result["merged_ontology_version"],
            evolution_hash=result["evolution_hash"],
        )
