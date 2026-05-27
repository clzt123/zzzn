"""CMF multi_domain_synthesis — Cross-domain insight synthesis with SHA-256 hashing."""
from __future__ import annotations

import hashlib
import uuid
from typing import Any

from cognition.meta_fabric.schemas import MultiDomainSynthesis


class MultiDomainSynthesisEngine:
    """Synthesizes insights across multiple knowledge domains with integrity hashing."""

    def synthesize(self, data: dict[str, Any]) -> dict[str, Any]:
        """Synthesize insights from multiple source domains.

        Args:
            data: Dict with optional keys: synthesis_id, source_domains, insights.

        Returns:
            Dict with synthesized insight, confidence, and cross-domain links.
        """
        synthesis_id: str = data.get("synthesis_id", str(uuid.uuid4()))
        source_domains: list[str] = data.get("source_domains", [])
        insights: list[str] = data.get("insights", [])

        if not isinstance(source_domains, list):
            source_domains = []
        if not isinstance(insights, list):
            insights = []

        num_domains = len(source_domains)

        # Synthesized insight: concatenate unique insights from domains
        unique_insights: list[str] = []
        seen: set[str] = set()
        for ins in insights:
            key = ins.strip().lower()
            if key and key not in seen:
                seen.add(key)
                unique_insights.append(ins)

        synthesized_insight = " | ".join(unique_insights) if unique_insights else "no insights"

        # Cross-domain links: combinations of 2 domains
        if num_domains >= 2:
            cross_domain_links = num_domains * (num_domains - 1) // 2
        else:
            cross_domain_links = 0

        # Synthesis confidence: increases with more domains and insights
        domain_factor = min(1.0, num_domains / 5.0)
        insight_factor = min(1.0, len(unique_insights) / 10.0)
        synthesis_confidence = round(domain_factor * 0.6 + insight_factor * 0.4, 4)

        # Synthesis hash
        hash_content = f"{synthesis_id}:{':'.join(source_domains)}:{synthesized_insight}"
        synthesis_hash = hashlib.sha256(hash_content.encode("utf-8")).hexdigest()

        return {
            "synthesis_id": synthesis_id,
            "source_domains": source_domains,
            "synthesized_insight": synthesized_insight,
            "synthesis_confidence": synthesis_confidence,
            "cross_domain_links": cross_domain_links,
            "synthesis_hash": synthesis_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> MultiDomainSynthesis:
        """Convert a synthesize result dict to a MultiDomainSynthesis schema object."""
        return MultiDomainSynthesis(**result)
