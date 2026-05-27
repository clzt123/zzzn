"""LargeScaleCollaborationOrchestrator — orchestrates large-scale human-AI collaboration assessment."""
from __future__ import annotations

import hashlib

from civilization.human_symbiosis.schemas import PREFIX, LargeScaleHumanAICollaboration


class LargeScaleCollaborationOrchestrator:
    """Assesses large-scale human-AI collaboration dynamics, synergy, and agency preservation."""

    def run(self, data: dict | None = None) -> dict:
        """Run collaboration assessment from provided data.

        Args:
            data: dict with optional keys: collaboration_domain, human_population_estimate,
                  ai_agents_count, collaboration_modality, synergy_score, human_agency_preservation,
                  collaboration_outcomes

        Returns:
            dict with collaboration metrics
        """
        if data is None:
            data = {}

        collaboration_domain = data.get("collaboration_domain", "")
        human_population_estimate = max(0, int(data.get("human_population_estimate", 0)))
        ai_agents_count = max(0, int(data.get("ai_agents_count", 0)))
        collaboration_modality = data.get("collaboration_modality", "")
        collaboration_outcomes = list(data.get("collaboration_outcomes", []))

        synergy_score = max(0.0, min(1.0, float(data.get("synergy_score", 0.0))))
        human_agency_preservation = max(0.0, min(1.0, float(data.get("human_agency_preservation", 0.0))))

        # Deterministic hash from data content
        hash_content = (
            f"{collaboration_domain}|{human_population_estimate}|{ai_agents_count}|"
            f"{collaboration_modality}|{synergy_score:.4f}|{human_agency_preservation:.4f}|"
            f"{'|'.join(sorted(collaboration_outcomes))}"
        )
        collaboration_hash = hashlib.sha256(hash_content.encode("utf-8")).hexdigest()

        return {
            "collaboration_domain": collaboration_domain,
            "human_population_estimate": human_population_estimate,
            "ai_agents_count": ai_agents_count,
            "collaboration_modality": collaboration_modality,
            "synergy_score": round(synergy_score, 4),
            "human_agency_preservation": round(human_agency_preservation, 4),
            "collaboration_outcomes": collaboration_outcomes,
            "collaboration_hash": collaboration_hash,
        }

    def to_schema(self, result: dict) -> LargeScaleHumanAICollaboration:
        """Convert result dict to LargeScaleHumanAICollaboration schema."""
        return LargeScaleHumanAICollaboration(
            collaboration_domain=result.get("collaboration_domain", ""),
            human_population_estimate=result.get("human_population_estimate", 0),
            ai_agents_count=result.get("ai_agents_count", 0),
            collaboration_modality=result.get("collaboration_modality", ""),
            synergy_score=result.get("synergy_score", 0.0),
            human_agency_preservation=result.get("human_agency_preservation", 0.0),
            collaboration_outcomes=result.get("collaboration_outcomes", []),
            collaboration_hash=result.get("collaboration_hash", ""),
        )
