"""federation/knowledge/pattern_learner — cross-factory pattern extraction"""

from __future__ import annotations

import uuid
from datetime import datetime

from federation.knowledge.schemas import CrossFactoryPattern, FederatedInsight


class CrossFactoryPatternLearner:
    """Learns and extracts patterns across multiple factories."""

    def learn(
        self,
        insights: list[FederatedInsight],
        min_factories: int = 2,
        correlation_threshold: float = 0.7,
    ) -> list[CrossFactoryPattern]:
        patterns: list[CrossFactoryPattern] = []
        grouped: dict[str, list[FederatedInsight]] = {}
        for ins in insights:
            grouped.setdefault(ins.insight_type, []).append(ins)

        for ins_type, group in grouped.items():
            if len(group) < min_factories:
                continue
            factories = list({i.source_factory for i in group})
            regions = list({i.source_region for i in group})
            if len(factories) < min_factories:
                continue

            avg_confidence = sum(i.confidence for i in group) / len(group)
            if avg_confidence < correlation_threshold:
                continue

            pattern_type_map = {
                "anomaly": "reliability",
                "rca": "reliability",
                "defect": "defect",
                "optimization": "performance",
            }
            pattern = CrossFactoryPattern(
                pattern_id=f"cfp-{uuid.uuid4().hex[:8]}",
                pattern_name=f"cross-factory-{ins_type}-{len(factories)}",
                pattern_type=pattern_type_map.get(ins_type, "defect"),
                affected_factories=sorted(factories),
                affected_regions=sorted(regions),
                severity=self._severity_from_confidence(avg_confidence),
                correlation_score=round(avg_confidence, 2),
                supporting_insights=[i.insight_id for i in group],
            )
            patterns.append(pattern)

        return patterns

    def _severity_from_confidence(self, confidence: float) -> str:
        if confidence >= 0.9:
            return "critical"
        elif confidence >= 0.7:
            return "high"
        elif confidence >= 0.5:
            return "medium"
        return "low"

    def extract_regional_map(
        self, patterns: list[CrossFactoryPattern]
    ) -> dict[str, list[str]]:
        region_map: dict[str, list[str]] = {}
        for pat in patterns:
            for region in pat.affected_regions:
                region_map.setdefault(region, []).append(pat.pattern_id)
        return region_map
