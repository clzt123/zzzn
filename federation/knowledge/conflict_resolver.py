"""federation/knowledge/conflict_resolver — cross-region semantic conflict resolution"""

from __future__ import annotations

import uuid

from federation.knowledge.schemas import SemanticConflictResolution


class SemanticConflictResolver:
    """Resolves semantic conflicts between regions using configurable strategies."""

    def resolve(
        self,
        region_a: str,
        region_b: str,
        conflicting_entity: str,
        conflict_type: str = "concept",
        region_a_value: str = "",
        region_b_value: str = "",
        confidence_a: float = 0.5,
        confidence_b: float = 0.5,
        strategy: str = "confidence_weighted",
        region_priorities: dict[str, int] | None = None,
    ) -> SemanticConflictResolution:
        if strategy == "majority_vote":
            resolved, res_conf = self._majority_vote(
                [(region_a_value, confidence_a), (region_b_value, confidence_b)]
            )
        elif strategy == "confidence_weighted":
            resolved, res_conf = self._confidence_weighted(region_a_value, confidence_a, region_b_value, confidence_b)
        elif strategy == "region_priority":
            resolved, res_conf = self._region_priority(
                region_a, region_b, region_a_value, region_b_value, region_priorities or {}
            )
        else:
            resolved, res_conf = region_a_value, confidence_a

        return SemanticConflictResolution(
            resolution_id=f"scr-{uuid.uuid4().hex[:8]}",
            conflict_type=conflict_type,
            region_a=region_a,
            region_b=region_b,
            conflicting_entity=conflicting_entity,
            resolution_strategy=strategy,
            resolved_value=resolved,
            resolution_confidence=round(res_conf, 4),
        )

    def _majority_vote(
        self, candidates: list[tuple[str, float]]
    ) -> tuple[str, float]:
        votes = Counter(c[0] for c in candidates)
        winner = votes.most_common(1)[0][0]
        conf = votes[winner] / len(candidates)
        return winner, conf

    def _confidence_weighted(
        self, value_a: str, conf_a: float, value_b: str, conf_b: float
    ) -> tuple[str, float]:
        if conf_a >= conf_b:
            return value_a, conf_a / (conf_a + conf_b) if (conf_a + conf_b) > 0 else 0.5
        return value_b, conf_b / (conf_a + conf_b) if (conf_a + conf_b) > 0 else 0.5

    def _region_priority(
        self,
        region_a: str,
        region_b: str,
        value_a: str,
        value_b: str,
        priorities: dict[str, int],
    ) -> tuple[str, float]:
        pri_a = priorities.get(region_a, 0)
        pri_b = priorities.get(region_b, 0)
        if pri_a >= pri_b:
            return value_a, 0.8
        return value_b, 0.8

    def resolve_batch(
        self,
        conflicts: list[dict],
        strategy: str = "confidence_weighted",
    ) -> list[SemanticConflictResolution]:
        resolutions: list[SemanticConflictResolution] = []
        for c in conflicts:
            resolutions.append(self.resolve(
                region_a=c.get("region_a", "unknown"),
                region_b=c.get("region_b", "unknown"),
                conflicting_entity=c.get("entity", "unknown"),
                conflict_type=c.get("type", "concept"),
                region_a_value=c.get("value_a", ""),
                region_b_value=c.get("value_b", ""),
                confidence_a=c.get("confidence_a", 0.5),
                confidence_b=c.get("confidence_b", 0.5),
                strategy=strategy,
                region_priorities=c.get("priorities"),
            ))
        return resolutions
