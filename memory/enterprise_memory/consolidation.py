"""memory/enterprise_memory/consolidation — memory consolidation engine"""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime

from .schemas import MemoryConsolidationEvent, PREFIX


class MemoryConsolidationEngine:
    """Engine for memory consolidation events tracking compression and strategy."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}

        segments_consolidated = int(data.get("segments_consolidated", data.get("segments", 0)))
        consolidation_strategy = str(data.get("consolidation_strategy", data.get("strategy", "")))

        # knowledge_compression_ratio from data or computed
        knowledge_compression_ratio = float(
            data.get("knowledge_compression_ratio", data.get("compression_ratio", 0.0))
        )
        if knowledge_compression_ratio == 0.0 and segments_consolidated > 0:
            # Compute compression ratio: if we consolidated many segments into 1
            knowledge_compression_ratio = min(1.0, 1.0 / segments_consolidated)

        knowledge_compression_ratio = max(0.0, knowledge_compression_ratio)

        # SHA-256 hash of content
        content = (
            f"{segments_consolidated}:{consolidation_strategy}:"
            f"{knowledge_compression_ratio:.4f}"
        )
        consolidation_hash = hashlib.sha256(content.encode()).hexdigest()

        consolidation_id = str(
            data.get(
                "consolidation_id",
                f"{PREFIX}-MC-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}",
            )
        )

        return {
            "consolidation_id": consolidation_id,
            "segments_consolidated": segments_consolidated,
            "consolidation_strategy": consolidation_strategy,
            "knowledge_compression_ratio": round(knowledge_compression_ratio, 4),
            "consolidation_hash": consolidation_hash,
        }

    def to_schema(self, result: dict) -> MemoryConsolidationEvent:
        return MemoryConsolidationEvent(
            consolidation_id=str(result.get("consolidation_id", "")),
            segments_consolidated=int(result.get("segments_consolidated", 0)),
            consolidation_strategy=str(result.get("consolidation_strategy", "")),
            knowledge_compression_ratio=round(
                float(result.get("knowledge_compression_ratio", 0.0)), 4
            ),
            consolidation_hash=str(result.get("consolidation_hash", "")),
        )
