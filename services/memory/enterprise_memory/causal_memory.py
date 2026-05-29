"""memory/enterprise_memory/causal_memory — RCA causal memory network"""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime

from .schemas import RCACausalMemoryNode, PREFIX


class RCACausalMemoryNetwork:
    """Manages RCA causal memory nodes with full graph lineage tracking."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}

        root_cause = str(data.get("root_cause", data.get("cause", "")))
        causal_links = list(data.get("causal_links", data.get("links", [])))
        related_incidents = list(data.get("related_incidents", data.get("incidents", [])))
        causal_strength = float(data.get("causal_strength", data.get("strength", 0.5)))

        # Clamp to [0, 1]
        causal_strength = max(0.0, min(1.0, causal_strength))

        # memory_retention = causal_strength * 0.9 (decay factor)
        memory_retention = round(causal_strength * 0.9, 4)

        # SHA-256 hash of content
        content = (
            f"{root_cause}:{'|'.join(sorted(causal_links))}:"
            f"{'|'.join(sorted(related_incidents))}:"
            f"{causal_strength:.4f}:{memory_retention:.4f}"
        )
        node_hash = hashlib.sha256(content.encode()).hexdigest()

        node_id = str(
            data.get(
                "node_id",
                f"{PREFIX}-RC-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}",
            )
        )

        return {
            "node_id": node_id,
            "root_cause": root_cause,
            "causal_links": causal_links,
            "related_incidents": related_incidents,
            "causal_strength": round(causal_strength, 4),
            "memory_retention": memory_retention,
            "node_hash": node_hash,
        }

    def to_schema(self, result: dict) -> RCACausalMemoryNode:
        return RCACausalMemoryNode(
            node_id=str(result.get("node_id", "")),
            root_cause=str(result.get("root_cause", "")),
            causal_links=list(result.get("causal_links", [])),
            related_incidents=list(result.get("related_incidents", [])),
            causal_strength=round(float(result.get("causal_strength", 0.0)), 4),
            memory_retention=round(float(result.get("memory_retention", 0.0)), 4),
            node_hash=str(result.get("node_hash", "")),
        )
