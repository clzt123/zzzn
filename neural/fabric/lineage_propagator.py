"""neural/fabric/lineage_propagator — semantic lineage propagator"""

from __future__ import annotations

import uuid
from datetime import datetime

from neural.fabric.schemas import SemanticLineagePropagation


class SemanticLineagePropagator:
    """Propagates semantic lineage across the neural fabric."""

    def propagate(self, data: dict | None = None) -> dict:
        payload = data or {}
        source_entity = payload.get("source_entity", "")
        target_entities = payload.get("target_entities", [])
        propagation_paths = payload.get("propagation_paths", [])

        lineage_depth = len(propagation_paths)
        target_count = len(target_entities)

        if target_count > 0 and lineage_depth > 0:
            propagation_pct = round(
                min(lineage_depth / target_count, 1.0) * 100.0, 2
            )
            if propagation_pct >= 100.0:
                propagation_status = "complete"
            else:
                propagation_status = "propagating"
        elif source_entity and target_entities:
            propagation_pct = 0.0
            propagation_status = "propagating"
        else:
            propagation_pct = 0.0
            propagation_status = "stalled"

        return {
            "source_entity": source_entity,
            "target_entities": target_entities,
            "propagation_paths": propagation_paths,
            "lineage_depth": lineage_depth,
            "propagation_pct": propagation_pct,
            "propagation_status": propagation_status,
            "started_at": payload.get("started_at", datetime.utcnow()),
            "completed_at": (
                datetime.utcnow() if propagation_status == "complete" else None
            ),
        }

    def to_schema(self, result: dict) -> SemanticLineagePropagation:
        return SemanticLineagePropagation(
            id=result.get("id", uuid.uuid4().hex),
            lineage_name=result.get("lineage_name", "semantic-lineage-propagation"),
            source_entity=result.get("source_entity", ""),
            target_entities=result.get("target_entities", []),
            propagation_paths=result.get("propagation_paths", []),
            lineage_depth=result.get("lineage_depth", 0),
            propagation_pct=result.get("propagation_pct", 0.0),
            propagation_status=result.get("propagation_status", "propagating"),
            started_at=result.get("started_at", datetime.utcnow()),
            completed_at=result.get("completed_at"),
        )
