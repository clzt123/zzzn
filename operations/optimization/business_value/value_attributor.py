from __future__ import annotations

import hashlib
from typing import Any, Dict, Optional

from .schemas import ValueAttribution, PREFIX


class ValueAttributor:
    """Attributes business value to sources with SHA-256 lineage hashing."""

    def __init__(self) -> None:
        pass

    def _extract_tenant_id(self, data: Optional[Dict[str, Any]]) -> str:
        if data and isinstance(data, dict):
            return str(data.get("tenant_id", "default"))
        return "default"

    def _hash_sources(self, sources: list[str]) -> str:
        payload = "|".join(sorted(sources)).encode("utf-8")
        return hashlib.sha256(payload).hexdigest()

    def run(self, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        tenant_id = self._extract_tenant_id(data)
        value_sources: list[str] = []
        attributed_value = 0.0

        if data and isinstance(data, dict):
            value_sources = list(data.get("value_sources", []))
            attributed_value = float(data.get("attributed_value", 0.0))

        attributed_value = max(attributed_value, 0.0)
        confidence = min(len(value_sources) / 10.0, 1.0) if value_sources else 0.5
        lineage_hash = self._hash_sources(value_sources)

        return {
            "tenant_id": tenant_id,
            "value_sources": value_sources,
            "attributed_value": attributed_value,
            "attribution_confidence": confidence,
            "value_lineage_hash": lineage_hash,
        }

    def to_schema(self, result: Dict[str, Any]) -> ValueAttribution:
        return ValueAttribution(
            value_sources=result.get("value_sources", []),
            attributed_value=result["attributed_value"],
            attribution_confidence=result["attribution_confidence"],
            value_lineage_hash=result["value_lineage_hash"],
            tenant_id=result.get("tenant_id", "default"),
        )
