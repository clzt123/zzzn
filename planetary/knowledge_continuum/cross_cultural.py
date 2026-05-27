from __future__ import annotations

import hashlib
from typing import Any

from planetary.knowledge_continuum.schemas import CrossCulturalKnowledgeBridge


class CrossCulturalKnowledgeBridgeEngine:
    """Bridges knowledge across cultures with translation equivalence scoring.

    Computes cultural context preservation and knowledge transfer success rates
    with deterministic bridge hashes for cryptographic verification.
    """

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data = data or {}

    def run(self) -> dict[str, Any]:
        culture_a = self._data.get("culture_a", "")
        culture_b = self._data.get("culture_b", "")
        shared_concepts = self._data.get("shared_concepts", [])
        translation_equivalence_score = self._clamp(self._data.get("translation_equivalence_score", 0.0))
        cultural_context_preservation = self._clamp(self._data.get("cultural_context_preservation", 0.0))
        bridging_artifacts_count = self._data.get("bridging_artifacts_count", len(shared_concepts))
        knowledge_transfer_success_rate = self._clamp(self._data.get("knowledge_transfer_success_rate", 0.0))
        bridge_hash = self._compute_hash(
            culture_a, culture_b, shared_concepts,
            translation_equivalence_score, cultural_context_preservation,
            bridging_artifacts_count, knowledge_transfer_success_rate,
        )
        return {
            "culture_a": culture_a,
            "culture_b": culture_b,
            "shared_concepts": shared_concepts,
            "translation_equivalence_score": round(translation_equivalence_score, 4),
            "cultural_context_preservation": round(cultural_context_preservation, 4),
            "bridging_artifacts_count": int(bridging_artifacts_count),
            "knowledge_transfer_success_rate": round(knowledge_transfer_success_rate, 4),
            "bridge_hash": bridge_hash,
        }

    def _clamp(self, value: float) -> float:
        return max(0.0, min(1.0, float(value)))

    def _compute_hash(
        self,
        culture_a: str,
        culture_b: str,
        concepts: list[str],
        equivalence: float,
        context: float,
        artifacts: int,
        success: float,
    ) -> str:
        content = (
            f"{culture_a}|{culture_b}|"
            f"{'|'.join(sorted(concepts))}|"
            f"{equivalence:.4f}|{context:.4f}|"
            f"{artifacts}|{success:.4f}"
        )
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    def to_schema(self, result: dict[str, Any]) -> CrossCulturalKnowledgeBridge:
        return CrossCulturalKnowledgeBridge(
            culture_a=result["culture_a"],
            culture_b=result["culture_b"],
            shared_concepts=result["shared_concepts"],
            translation_equivalence_score=result["translation_equivalence_score"],
            cultural_context_preservation=result["cultural_context_preservation"],
            bridging_artifacts_count=result["bridging_artifacts_count"],
            knowledge_transfer_success_rate=result["knowledge_transfer_success_rate"],
            bridge_hash=result["bridge_hash"],
        )
