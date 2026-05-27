"""federation/knowledge/defect_intelligence — anonymized defect sharing"""

from __future__ import annotations

import uuid

from federation.knowledge.schemas import SharedDefectIntelligence


class SharedDefectIntelManager:
    """Manages anonymized cross-tenant defect intelligence sharing."""

    def __init__(self) -> None:
        self._shared_defects: dict[str, SharedDefectIntelligence] = {}

    def share(
        self,
        defect_signature: str,
        source_region: str,
        category: str = "code",
        description: str = "",
        mitigation: str = "",
        tenant_ids: list[str] | None = None,
    ) -> SharedDefectIntelligence:
        defect = SharedDefectIntelligence(
            defect_id=f"sdi-{uuid.uuid4().hex[:8]}",
            defect_signature=defect_signature,
            defect_category=category,
            anonymized_description=self._anonymize_description(description, tenant_ids or []),
            mitigation_strategy=mitigation,
            affected_tenant_count=len(tenant_ids or []),
            source_region=source_region,
            shareable=True,
        )
        self._shared_defects[defect.defect_id] = defect
        return defect

    def _anonymize_description(
        self, description: str, tenant_ids: list[str]
    ) -> str:
        result = description
        for i, tid in enumerate(tenant_ids):
            result = result.replace(tid, f"tenant_{i}")
        return result

    def find_similar(
        self, defect_signature: str, min_similarity: float = 0.5
    ) -> list[SharedDefectIntelligence]:
        similar: list[SharedDefectIntelligence] = []
        for defect in self._shared_defects.values():
            if not defect.shareable:
                continue
            sim = self._signature_similarity(defect_signature, defect.defect_signature)
            if sim >= min_similarity:
                similar.append(defect)
        return sorted(similar, key=lambda d: d.shared_at, reverse=True)

    def _signature_similarity(self, sig_a: str, sig_b: str) -> float:
        tokens_a = set(sig_a.lower().split())
        tokens_b = set(sig_b.lower().split())
        if not tokens_a or not tokens_b:
            return 0.0
        intersection = len(tokens_a & tokens_b)
        union = len(tokens_a | tokens_b)
        return intersection / union

    def total_shared(self) -> int:
        return len(self._shared_defects)
