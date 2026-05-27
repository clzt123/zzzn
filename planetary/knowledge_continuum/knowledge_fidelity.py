from __future__ import annotations

import hashlib
from typing import Any

from planetary.knowledge_continuum.schemas import LongHorizonKnowledgeFidelity


class LongHorizonKnowledgeFidelityMonitor:
    """Monitors long-horizon knowledge fidelity across transmission generations.

    Tracks fidelity scores, information loss rates, and corruption detection
    with cryptographic fidelity hashes for verifiable provenance.
    """

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data = data or {}

    def run(self) -> dict[str, Any]:
        knowledge_origin_date = self._data.get("knowledge_origin_date", "")
        fidelity_score = self._clamp(self._data.get("fidelity_score", 0.0))
        information_loss_rate = self._clamp(self._data.get("information_loss_rate", 0.0))
        preservation_method = self._data.get("preservation_method", "")
        verification_sources = self._data.get("verification_sources", [])
        transmission_generations = self._data.get("transmission_generations", 0)
        corruption_detected = self._data.get("corruption_detected", False)
        fidelity_hash = self._compute_hash(
            knowledge_origin_date, fidelity_score, information_loss_rate,
            preservation_method, verification_sources,
            transmission_generations, corruption_detected,
        )
        return {
            "knowledge_origin_date": knowledge_origin_date,
            "fidelity_score": round(fidelity_score, 4),
            "information_loss_rate": round(information_loss_rate, 4),
            "preservation_method": preservation_method,
            "verification_sources": verification_sources,
            "transmission_generations": int(transmission_generations),
            "corruption_detected": bool(corruption_detected),
            "fidelity_hash": fidelity_hash,
        }

    def _clamp(self, value: float) -> float:
        return max(0.0, min(1.0, float(value)))

    def _compute_hash(
        self,
        origin: str,
        fidelity_score: float,
        loss_rate: float,
        method: str,
        sources: list[str],
        generations: int,
        corruption: bool,
    ) -> str:
        content = (
            f"{origin}|{fidelity_score:.4f}|{loss_rate:.4f}|"
            f"{method}|{'|'.join(sorted(sources))}|"
            f"{generations}|{corruption}"
        )
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    def to_schema(self, result: dict[str, Any]) -> LongHorizonKnowledgeFidelity:
        return LongHorizonKnowledgeFidelity(
            knowledge_origin_date=result["knowledge_origin_date"],
            fidelity_score=result["fidelity_score"],
            information_loss_rate=result["information_loss_rate"],
            preservation_method=result["preservation_method"],
            verification_sources=result["verification_sources"],
            transmission_generations=result["transmission_generations"],
            corruption_detected=result["corruption_detected"],
            fidelity_hash=result["fidelity_hash"],
        )
