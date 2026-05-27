"""CivilizationScaleCoLearningEngine — models civilization-scale collective learning and knowledge transfer."""
from __future__ import annotations

import hashlib

from civilization.human_symbiosis.schemas import PREFIX, CivilizationScaleCoLearning


class CivilizationScaleCoLearningEngine:
    """Engine for modeling collective learning, skill transfer, and knowledge retention at civilization scale."""

    def run(self, data: dict | None = None) -> dict:
        """Model civilization-scale co-learning from provided data.

        Args:
            data: dict with optional keys: learning_domain, participating_population,
                  knowledge_retention_rate, skill_transfer_effectiveness, cross_generational_transfer,
                  collective_intelligence_gain, learning_artifacts_count

        Returns:
            dict with co-learning metrics
        """
        if data is None:
            data = {}

        learning_domain = data.get("learning_domain", "")
        participating_population = max(0, int(data.get("participating_population", 0)))
        learning_artifacts_count = max(0, int(data.get("learning_artifacts_count", 0)))

        knowledge_retention_rate = max(0.0, min(1.0, float(data.get("knowledge_retention_rate", 0.0))))
        skill_transfer_effectiveness = max(0.0, min(1.0, float(data.get("skill_transfer_effectiveness", 0.0))))
        cross_generational_transfer = max(0.0, min(1.0, float(data.get("cross_generational_transfer", 0.0))))
        collective_intelligence_gain = max(0.0, min(1.0, float(data.get("collective_intelligence_gain", 0.0))))

        # Deterministic hash from data content
        hash_content = (
            f"{learning_domain}|{participating_population}|"
            f"{knowledge_retention_rate:.4f}|{skill_transfer_effectiveness:.4f}|"
            f"{cross_generational_transfer:.4f}|{collective_intelligence_gain:.4f}|"
            f"{learning_artifacts_count}"
        )
        learning_hash = hashlib.sha256(hash_content.encode("utf-8")).hexdigest()

        return {
            "learning_domain": learning_domain,
            "participating_population": participating_population,
            "knowledge_retention_rate": round(knowledge_retention_rate, 4),
            "skill_transfer_effectiveness": round(skill_transfer_effectiveness, 4),
            "cross_generational_transfer": round(cross_generational_transfer, 4),
            "collective_intelligence_gain": round(collective_intelligence_gain, 4),
            "learning_artifacts_count": learning_artifacts_count,
            "learning_hash": learning_hash,
        }

    def to_schema(self, result: dict) -> CivilizationScaleCoLearning:
        """Convert result dict to CivilizationScaleCoLearning schema."""
        return CivilizationScaleCoLearning(
            learning_domain=result.get("learning_domain", ""),
            participating_population=result.get("participating_population", 0),
            knowledge_retention_rate=result.get("knowledge_retention_rate", 0.0),
            skill_transfer_effectiveness=result.get("skill_transfer_effectiveness", 0.0),
            cross_generational_transfer=result.get("cross_generational_transfer", 0.0),
            collective_intelligence_gain=result.get("collective_intelligence_gain", 0.0),
            learning_artifacts_count=result.get("learning_artifacts_count", 0),
            learning_hash=result.get("learning_hash", ""),
        )
