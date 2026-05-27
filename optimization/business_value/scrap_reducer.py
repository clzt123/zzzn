from __future__ import annotations

import hashlib
from typing import Any, Dict, Optional

from .schemas import ScrapReductionIntelligence, PREFIX


class ScrapReductionAnalyzer:
    """Analyzes scrap reduction for business value using SHA-256 evidence hashing."""

    def __init__(self) -> None:
        pass

    def _extract_tenant_id(self, data: Optional[Dict[str, Any]]) -> str:
        if data and isinstance(data, dict):
            return str(data.get("tenant_id", "default"))
        return "default"

    def _hash_evidence(self, before: float, after: float) -> str:
        payload = f"{before:.6f}|{after:.6f}".encode("utf-8")
        return hashlib.sha256(payload).hexdigest()

    def run(self, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        tenant_id = self._extract_tenant_id(data)
        scrap_rate_before = 0.0
        scrap_rate_after = 0.0
        categories: list[str] = []

        if data and isinstance(data, dict):
            scrap_rate_before = float(data.get("scrap_rate_before", 0.0))
            scrap_rate_after = float(data.get("scrap_rate_after", 0.0))
            categories = list(data.get("scrap_categories", []))

        scrap_rate_before = min(max(scrap_rate_before, 0.0), 1.0)
        scrap_rate_after = min(max(scrap_rate_after, 0.0), 1.0)

        if scrap_rate_before > 0:
            reduction = max((scrap_rate_before - scrap_rate_after) / scrap_rate_before, 0.0)
        else:
            reduction = 1.0 if scrap_rate_after == 0.0 else 0.0

        return {
            "tenant_id": tenant_id,
            "scrap_rate_before": scrap_rate_before,
            "scrap_rate_after": scrap_rate_after,
            "reduction_percentage": round(min(reduction, 1.0), 4),
            "scrap_categories": categories,
            "evidence_hash": self._hash_evidence(scrap_rate_before, scrap_rate_after),
        }

    def to_schema(self, result: Dict[str, Any]) -> ScrapReductionIntelligence:
        return ScrapReductionIntelligence(
            scrap_rate_before=result["scrap_rate_before"],
            scrap_rate_after=result["scrap_rate_after"],
            reduction_percentage=result["reduction_percentage"],
            scrap_categories=result.get("scrap_categories", []),
            tenant_id=result.get("tenant_id", "default"),
        )
