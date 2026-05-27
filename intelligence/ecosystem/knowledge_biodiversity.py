"""Knowledge Biodiversity Analyzer."""

from __future__ import annotations

from typing import Any

from .schemas import KnowledgeBiodiversity


class KnowledgeBiodiversityAnalyzer:
    """Analyzes knowledge biodiversity across domains."""

    def analyze(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyze knowledge biodiversity and compute biodiversity index.

        Args:
            data: Optional dictionary with keys: biodiversity_id, knowledge_domains,
                  domain_distribution.

        Returns:
            A dict containing the biodiversity analysis with computed index.
        """
        if data is None:
            data = {}

        biodiversity_id = data.get("biodiversity_id", "BIO-00000000")
        knowledge_domains = data.get("knowledge_domains", [])
        domain_distribution = data.get("domain_distribution", {})

        # Compute biodiversity index: higher with more domains and more even distribution
        num_domains = len(knowledge_domains)
        if num_domains == 0:
            biodiversity_index = 0.0
            at_risk_domains = []
        else:
            # Shannon-like diversity: evenness * richness
            distribution_values = list(domain_distribution.values()) if domain_distribution else []
            if distribution_values:
                avg_distribution = sum(distribution_values) / len(distribution_values)
                biodiversity_index = min(
                    1.0,
                    (num_domains / 10.0) * (1.0 - abs(avg_distribution - 1.0 / num_domains)),
                )
            else:
                biodiversity_index = min(1.0, num_domains / 10.0)

            # Identify at-risk domains (those with low distribution share)
            threshold = 1.0 / (num_domains * 2) if num_domains > 0 else 0
            at_risk_domains = [
                domain
                for domain in knowledge_domains
                if domain_distribution.get(domain, 0.0) < threshold
            ]

        return {
            "biodiversity_id": biodiversity_id,
            "knowledge_domains": knowledge_domains,
            "domain_distribution": domain_distribution,
            "biodiversity_index": round(biodiversity_index, 4),
            "at_risk_domains": at_risk_domains,
        }

    def to_schema(self, result: dict[str, Any]) -> KnowledgeBiodiversity:
        """Convert biodiversity analysis result to a KnowledgeBiodiversity schema instance."""
        return KnowledgeBiodiversity(**result)
