"""memory/enterprise_memory/retrieval — memory retrieval engine"""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime

from .schemas import MemoryRetrievalQuery, PREFIX


class MemoryRetrievalEngine:
    """Engine for memory retrieval queries with precision and latency tracking."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}

        query_text = str(data.get("query_text", data.get("query", "")))
        retrieved_segments = list(data.get("retrieved_segments", data.get("segments", [])))
        retrieval_precision = float(data.get("retrieval_precision", data.get("precision", 0.5)))
        retrieval_latency = float(data.get("retrieval_latency", data.get("latency", 0.0)))

        # Clamp precision to [0, 1], latency must be >= 0
        retrieval_precision = max(0.0, min(1.0, retrieval_precision))
        retrieval_latency = max(0.0, retrieval_latency)

        # SHA-256 hash of content
        content = (
            f"{query_text}:{'|'.join(sorted(retrieved_segments))}:"
            f"{retrieval_precision:.4f}:{retrieval_latency:.4f}"
        )
        query_hash = hashlib.sha256(content.encode()).hexdigest()

        query_id = str(
            data.get(
                "query_id",
                f"{PREFIX}-RQ-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}",
            )
        )

        return {
            "query_id": query_id,
            "query_text": query_text,
            "retrieved_segments": retrieved_segments,
            "retrieval_precision": round(retrieval_precision, 4),
            "retrieval_latency": round(retrieval_latency, 4),
            "query_hash": query_hash,
        }

    def to_schema(self, result: dict) -> MemoryRetrievalQuery:
        return MemoryRetrievalQuery(
            query_id=str(result.get("query_id", "")),
            query_text=str(result.get("query_text", "")),
            retrieved_segments=list(result.get("retrieved_segments", [])),
            retrieval_precision=round(float(result.get("retrieval_precision", 0.0)), 4),
            retrieval_latency=round(float(result.get("retrieval_latency", 0.0)), 4),
            query_hash=str(result.get("query_hash", "")),
        )
