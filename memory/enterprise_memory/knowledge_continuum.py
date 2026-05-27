"""memory/enterprise_memory/knowledge_continuum — knowledge continuum manager"""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime

from .schemas import KnowledgeContinuumSegment, PREFIX


class KnowledgeContinuumManager:
    """Manages knowledge continuum segments across time periods and domains."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}

        time_period_start = data.get(
            "time_period_start",
            data.get("start", datetime.utcnow()),
        )
        if isinstance(time_period_start, str):
            time_period_start = datetime.fromisoformat(time_period_start)

        time_period_end = data.get(
            "time_period_end",
            data.get("end", datetime.utcnow()),
        )
        if isinstance(time_period_end, str):
            time_period_end = datetime.fromisoformat(time_period_end)

        knowledge_domain = str(data.get("knowledge_domain", data.get("domain", "general")))
        key_insights = list(data.get("key_insights", data.get("insights", [])))
        segment_coverage = float(data.get("segment_coverage", data.get("coverage", 0.5)))

        # Clamp to [0, 1]
        segment_coverage = max(0.0, min(1.0, segment_coverage))

        # SHA-256 hash of content
        content = (
            f"{time_period_start.isoformat()}:{time_period_end.isoformat()}:"
            f"{knowledge_domain}:{'|'.join(sorted(key_insights))}:"
            f"{segment_coverage:.4f}"
        )
        segment_hash = hashlib.sha256(content.encode()).hexdigest()

        # Build segment_id if not provided
        segment_id = str(
            data.get(
                "segment_id",
                f"{PREFIX}-KC-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}",
            )
        )

        return {
            "segment_id": segment_id,
            "time_period_start": time_period_start,
            "time_period_end": time_period_end,
            "knowledge_domain": knowledge_domain,
            "key_insights": key_insights,
            "segment_coverage": round(segment_coverage, 4),
            "segment_hash": segment_hash,
        }

    def to_schema(self, result: dict) -> KnowledgeContinuumSegment:
        return KnowledgeContinuumSegment(
            segment_id=str(result.get("segment_id", "")),
            time_period_start=result.get("time_period_start", datetime.utcnow()),
            time_period_end=result.get("time_period_end", datetime.utcnow()),
            knowledge_domain=str(result.get("knowledge_domain", "")),
            key_insights=list(result.get("key_insights", [])),
            segment_coverage=round(float(result.get("segment_coverage", 0.0)), 4),
            segment_hash=str(result.get("segment_hash", "")),
        )
