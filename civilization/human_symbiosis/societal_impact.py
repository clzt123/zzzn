"""AISocietalImpactGovernanceEngine — governs and assesses AI's societal impact across populations."""
from __future__ import annotations

import hashlib

from civilization.human_symbiosis.schemas import PREFIX, AISocietalImpactGovernance


class AISocietalImpactGovernanceEngine:
    """Governs AI societal impact through assessment, mitigation, and compliance tracking."""

    def run(self, data: dict | None = None) -> dict:
        """Assess AI societal impact from provided data.

        Args:
            data: dict with optional keys: impact_domain, affected_population_segments,
                  positive_impact_score, negative_impact_score, mitigation_strategies,
                  stakeholder_consensus_level, regulatory_compliance_score

        Returns:
            dict with societal impact metrics
        """
        if data is None:
            data = {}

        impact_domain = data.get("impact_domain", "")
        affected_population_segments = list(data.get("affected_population_segments", []))
        mitigation_strategies = list(data.get("mitigation_strategies", []))

        positive_impact_score = max(0.0, min(1.0, float(data.get("positive_impact_score", 0.0))))
        negative_impact_score = max(0.0, min(1.0, float(data.get("negative_impact_score", 0.0))))
        stakeholder_consensus_level = max(0.0, min(1.0, float(data.get("stakeholder_consensus_level", 0.0))))
        regulatory_compliance_score = max(0.0, min(1.0, float(data.get("regulatory_compliance_score", 0.0))))

        # Deterministic hash from data content
        hash_content = (
            f"{impact_domain}|"
            f"{'|'.join(sorted(affected_population_segments))}|"
            f"{positive_impact_score:.4f}|{negative_impact_score:.4f}|"
            f"{'|'.join(sorted(mitigation_strategies))}|"
            f"{stakeholder_consensus_level:.4f}|{regulatory_compliance_score:.4f}"
        )
        governance_hash = hashlib.sha256(hash_content.encode("utf-8")).hexdigest()

        return {
            "impact_domain": impact_domain,
            "affected_population_segments": affected_population_segments,
            "positive_impact_score": round(positive_impact_score, 4),
            "negative_impact_score": round(negative_impact_score, 4),
            "mitigation_strategies": mitigation_strategies,
            "stakeholder_consensus_level": round(stakeholder_consensus_level, 4),
            "regulatory_compliance_score": round(regulatory_compliance_score, 4),
            "governance_hash": governance_hash,
        }

    def to_schema(self, result: dict) -> AISocietalImpactGovernance:
        """Convert result dict to AISocietalImpactGovernance schema."""
        return AISocietalImpactGovernance(
            impact_domain=result.get("impact_domain", ""),
            affected_population_segments=result.get("affected_population_segments", []),
            positive_impact_score=result.get("positive_impact_score", 0.0),
            negative_impact_score=result.get("negative_impact_score", 0.0),
            mitigation_strategies=result.get("mitigation_strategies", []),
            stakeholder_consensus_level=result.get("stakeholder_consensus_level", 0.0),
            regulatory_compliance_score=result.get("regulatory_compliance_score", 0.0),
            governance_hash=result.get("governance_hash", ""),
        )
