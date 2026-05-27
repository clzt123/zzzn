"""CMF semantic_memory — Semantic memory engine with SHA-256 content hashing."""
from __future__ import annotations

import hashlib
import time
import uuid
from typing import Any

from cognition.meta_fabric.schemas import SemanticCivilizationMemory


class SemanticCivilizationMemoryEngine:
    """Stores and retrieves semantic memories with content snapshot hashing."""

    def store(self, data: dict[str, Any]) -> dict[str, Any]:
        """Store a semantic memory entry with content snapshot hashing.

        Args:
            data: Dict with optional keys: memory_id, memory_type, content, storage_tier, linked_lineages.

        Returns:
            Dict with content snapshot hash, retrieval latency, and memory integrity.
        """
        memory_id: str = data.get("memory_id", str(uuid.uuid4()))
        memory_type: str = data.get("memory_type", "general")
        content: str = data.get("content", "")
        storage_tier: str = data.get("storage_tier", "hot")
        linked_lineages: list[str] = data.get("linked_lineages", [])

        if not isinstance(linked_lineages, list):
            linked_lineages = []

        # Hash the content snapshot
        content_snapshot_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()

        # Simulate retrieval latency based on storage tier
        start = time.perf_counter()
        tier_latency = {"hot": 0.5, "warm": 2.0, "cold": 10.0}
        base_latency = tier_latency.get(storage_tier, 1.0)
        retrieval_latency_ms = round((time.perf_counter() - start) * 1000.0 + base_latency, 4)

        # Memory integrity: linked lineages improve integrity
        memory_integrity = round(min(100.0, 90.0 + len(linked_lineages) * 2.0), 2)

        return {
            "memory_id": memory_id,
            "memory_type": memory_type,
            "content_snapshot_hash": content_snapshot_hash,
            "storage_tier": storage_tier,
            "retrieval_latency_ms": retrieval_latency_ms,
            "memory_integrity": memory_integrity,
            "linked_lineages": linked_lineages,
        }

    def to_schema(self, result: dict[str, Any]) -> SemanticCivilizationMemory:
        """Convert a store result dict to a SemanticCivilizationMemory schema object."""
        return SemanticCivilizationMemory(**result)
