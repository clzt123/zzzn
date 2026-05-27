"""federation/knowledge/rca_correlation — cross-region RCA correlation"""

from __future__ import annotations

import uuid

from federation.knowledge.schemas import FederatedRCACorrelation


class FederatedRCACorrelator:
    """Correlates root cause analyses across regions and factories."""

    def correlate(
        self,
        rca_records: list[dict],
        min_similarity: float = 0.6,
    ) -> list[FederatedRCACorrelation]:
        correlations: list[FederatedRCACorrelation] = []
        processed: set[str] = set()

        for i, rca_a in enumerate(rca_records):
            if rca_a.get("id", "") in processed:
                continue
            correlated_ids: list[str] = []
            affected_factories: list[str] = [rca_a.get("factory", "unknown")]
            for j, rca_b in enumerate(rca_records):
                if i >= j:
                    continue
                similarity = self._compute_similarity(rca_a, rca_b)
                if similarity >= min_similarity:
                    correlated_ids.append(rca_b.get("id", f"rca-{j}"))
                    affected_factories.append(rca_b.get("factory", "unknown"))
                    processed.add(rca_b.get("id", ""))

            if correlated_ids:
                correlation = FederatedRCACorrelation(
                    correlation_id=f"frcac-{uuid.uuid4().hex[:8]}",
                    primary_rca_id=rca_a.get("id", "unknown"),
                    correlated_rca_ids=correlated_ids,
                    correlation_strength=round(
                        self._compute_correlation_strength(rca_a, correlated_ids, rca_records), 2
                    ),
                    shared_root_cause=self._extract_shared_cause(rca_a, correlated_ids, rca_records),
                    cross_region=self._is_cross_region(rca_a, correlated_ids, rca_records),
                    affected_factories=list(set(affected_factories)),
                )
                correlations.append(correlation)
                processed.add(rca_a.get("id", ""))

        return correlations

    def _compute_similarity(self, rca_a: dict, rca_b: dict) -> float:
        keywords_a = set(rca_a.get("keywords", []))
        keywords_b = set(rca_b.get("keywords", []))
        if not keywords_a or not keywords_b:
            return 0.0
        intersection = len(keywords_a & keywords_b)
        union = len(keywords_a | keywords_b)
        return intersection / union if union > 0 else 0.0

    def _compute_correlation_strength(
        self, primary: dict, correlated_ids: list[str], all_records: list[dict]
    ) -> float:
        if not correlated_ids:
            return 0.0
        total = sum(
            self._compute_similarity(primary, r)
            for r in all_records
            if r.get("id") in correlated_ids
        )
        return min(1.0, total / len(correlated_ids))

    def _extract_shared_cause(
        self, primary: dict, correlated_ids: list[str], all_records: list[dict]
    ) -> str:
        causes: list[str] = [primary.get("root_cause", "")]
        for rca in all_records:
            if rca.get("id") in correlated_ids:
                causes.append(rca.get("root_cause", ""))
        return max(set(causes), key=causes.count) if causes else ""

    def _is_cross_region(
        self, primary: dict, correlated_ids: list[str], all_records: list[dict]
    ) -> bool:
        regions = {primary.get("region", "")}
        for rca in all_records:
            if rca.get("id") in correlated_ids:
                regions.add(rca.get("region", ""))
        return len(regions) > 1
