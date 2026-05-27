from __future__ import annotations

import hashlib
from typing import Any

from planetary.knowledge_continuum.schemas import GlobalKnowledgeContinuumSegment


class GlobalKnowledgeContinuumManager:
    """Manages global knowledge continuum segments with deterministic SHA-256 hashing.

    Tracks knowledge segments across time periods and regions, computing
    segment coverage and cryptographic hashes for verification.
    """

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data = data or {}

    def run(self) -> dict[str, Any]:
        knowledge_domain = self._data.get("knowledge_domain", "")
        time_period_start = self._data.get("time_period_start", "")
        time_period_end = self._data.get("time_period_end", "")
        key_insights = self._data.get("key_insights", [])
        contributing_regions = self._data.get("contributing_regions", [])
        segment_coverage = self._clamp(self._data.get("segment_coverage", 0.0))
        predecessor_segment_id = self._data.get("predecessor_segment_id", "")
        successor_segment_id = self._data.get("successor_segment_id", "")
        segment_hash = self._compute_hash(
            knowledge_domain, time_period_start, time_period_end,
            key_insights, contributing_regions, segment_coverage,
        )
        return {
            "knowledge_domain": knowledge_domain,
            "time_period_start": time_period_start,
            "time_period_end": time_period_end,
            "key_insights": key_insights,
            "contributing_regions": contributing_regions,
            "segment_coverage": round(segment_coverage, 4),
            "predecessor_segment_id": predecessor_segment_id,
            "successor_segment_id": successor_segment_id,
            "segment_hash": segment_hash,
        }

    def _clamp(self, value: float) -> float:
        return max(0.0, min(1.0, float(value)))

    def _compute_hash(
        self,
        domain: str,
        start: str,
        end: str,
        insights: list[str],
        regions: list[str],
        coverage: float,
    ) -> str:
        content = (
            f"{domain}|{start}|{end}|"
            f"{'|'.join(sorted(insights))}|"
            f"{'|'.join(sorted(regions))}|"
            f"{coverage:.4f}"
        )
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    def to_schema(self, result: dict[str, Any]) -> GlobalKnowledgeContinuumSegment:
        return GlobalKnowledgeContinuumSegment(
            knowledge_domain=result["knowledge_domain"],
            time_period_start=result["time_period_start"],
            time_period_end=result["time_period_end"],
            key_insights=result["key_insights"],
            contributing_regions=result["contributing_regions"],
            segment_coverage=result["segment_coverage"],
            predecessor_segment_id=result["predecessor_segment_id"],
            successor_segment_id=result["successor_segment_id"],
            segment_hash=result["segment_hash"],
        )
