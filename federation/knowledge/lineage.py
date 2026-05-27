"""federation/knowledge/lineage — immutable knowledge lineage tracking"""

from __future__ import annotations

import hashlib
import uuid

from federation.knowledge.schemas import LineageGraph


class KnowledgeLineageTracker:
    """Tracks immutable lineage of knowledge transformations."""

    def __init__(self) -> None:
        self._lineages: dict[str, LineageGraph] = {}
        self._content_store: dict[str, str] = {}

    def record(
        self,
        source_insight_id: str,
        content: str,
        transformation: str = "",
        parent_lineage_id: str | None = None,
    ) -> LineageGraph:
        content_hash = hashlib.sha256(content.encode()).hexdigest()[:16]
        lineage = LineageGraph(
            lineage_id=f"lineage-{uuid.uuid4().hex[:8]}",
            source_insight_id=source_insight_id,
            parent_lineage_id=parent_lineage_id,
            transformation=transformation,
            content_hash=content_hash,
            immutable=True,
        )
        self._lineages[lineage.lineage_id] = lineage
        self._content_store[content_hash] = content
        return lineage

    def derive(
        self,
        source_lineage_id: str,
        new_content: str,
        transformation: str = "",
    ) -> LineageGraph | None:
        parent = self._lineages.get(source_lineage_id)
        if parent is None:
            return None
        return self.record(
            source_insight_id=parent.source_insight_id,
            content=new_content,
            transformation=transformation,
            parent_lineage_id=source_lineage_id,
        )

    def verify(self, lineage_id: str, expected_content: str) -> bool:
        lineage = self._lineages.get(lineage_id)
        if lineage is None:
            return False
        expected_hash = hashlib.sha256(expected_content.encode()).hexdigest()[:16]
        return lineage.content_hash == expected_hash

    def get_ancestry(self, lineage_id: str) -> list[LineageGraph]:
        ancestry: list[LineageGraph] = []
        current = self._lineages.get(lineage_id)
        while current is not None:
            ancestry.append(current)
            current = self._lineages.get(current.parent_lineage_id) if current.parent_lineage_id else None
        return ancestry

    def total_entries(self) -> int:
        return len(self._lineages)
