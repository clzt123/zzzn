from __future__ import annotations

import hashlib
from typing import Any

from planetary.knowledge_continuum.schemas import MultilingualIndustrialKnowledgeFusion


class MultilingualIndustrialKnowledgeFusionEngine:
    """Fuses multilingual industrial knowledge across languages and domains.

    Computes translation accuracy, semantic preservation, and cross-lingual
    entity resolution with deterministic SHA-256 fusion hashes.
    """

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data = data or {}

    def run(self) -> dict[str, Any]:
        source_languages = self._data.get("source_languages", [])
        target_language = self._data.get("target_language", "")
        knowledge_domains = self._data.get("knowledge_domains", [])
        translation_accuracy = self._clamp(self._data.get("translation_accuracy", 0.0))
        semantic_preservation_score = self._clamp(self._data.get("semantic_preservation_score", 0.0))
        cross_lingual_entity_resolution = self._clamp(self._data.get("cross_lingual_entity_resolution", 0.0))
        fused_knowledge_artifacts = self._data.get("fused_knowledge_artifacts", [])
        fusion_hash = self._compute_hash(
            source_languages, target_language, knowledge_domains,
            translation_accuracy, semantic_preservation_score,
            cross_lingual_entity_resolution, fused_knowledge_artifacts,
        )
        return {
            "source_languages": source_languages,
            "target_language": target_language,
            "knowledge_domains": knowledge_domains,
            "translation_accuracy": round(translation_accuracy, 4),
            "semantic_preservation_score": round(semantic_preservation_score, 4),
            "cross_lingual_entity_resolution": round(cross_lingual_entity_resolution, 4),
            "fused_knowledge_artifacts": fused_knowledge_artifacts,
            "fusion_hash": fusion_hash,
        }

    def _clamp(self, value: float) -> float:
        return max(0.0, min(1.0, float(value)))

    def _compute_hash(
        self,
        sources: list[str],
        target: str,
        domains: list[str],
        accuracy: float,
        semantic: float,
        entity: float,
        artifacts: list[str],
    ) -> str:
        content = (
            f"{'|'.join(sorted(sources))}|{target}|"
            f"{'|'.join(sorted(domains))}|"
            f"{accuracy:.4f}|{semantic:.4f}|{entity:.4f}|"
            f"{'|'.join(sorted(artifacts))}"
        )
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    def to_schema(self, result: dict[str, Any]) -> MultilingualIndustrialKnowledgeFusion:
        return MultilingualIndustrialKnowledgeFusion(
            source_languages=result["source_languages"],
            target_language=result["target_language"],
            knowledge_domains=result["knowledge_domains"],
            translation_accuracy=result["translation_accuracy"],
            semantic_preservation_score=result["semantic_preservation_score"],
            cross_lingual_entity_resolution=result["cross_lingual_entity_resolution"],
            fused_knowledge_artifacts=result["fused_knowledge_artifacts"],
            fusion_hash=result["fusion_hash"],
        )
