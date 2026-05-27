from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any

from ecosystem.supraintelligence.schemas import (
    PREFIX,
    IntelligenceResiliencePropagation,
)


class IntelligenceResiliencePropagationEngine:
    """Propagates intelligence resilience across ecosystems with SHA-256 hashing."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self.data = data or {}

    def process(self) -> dict[str, Any]:
        source = self.data.get("source_ecosystem", "unknown")
        if not isinstance(source, str):
            source = "unknown"
        targets = self.data.get("propagation_targets", [])
        if not isinstance(targets, list):
            targets = []
        transfer_pct = self.data.get("resilience_transfer_pct", 0.0)
        if not isinstance(transfer_pct, (int, float)):
            transfer_pct = 0.0
        success = self.data.get("propagation_success", False)
        if not isinstance(success, bool):
            success = False

        transfer_pct = max(0.0, min(100.0, transfer_pct))

        # Generate SHA-256 propagation hash
        hash_input = f"{source}:{','.join(sorted(targets))}:{transfer_pct:.4f}:{success}:{datetime.utcnow().isoformat()}"
        propagation_hash = hashlib.sha256(hash_input.encode("utf-8")).hexdigest()

        return {
            "resilience_id": self.data.get(
                "resilience_id",
                f"{PREFIX}-RES-{uuid.uuid4().hex[:8]}",
            ),
            "source_ecosystem": source,
            "propagation_targets": targets,
            "resilience_transfer_pct": round(transfer_pct, 4),
            "propagation_success": success,
            "propagation_hash": propagation_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> IntelligenceResiliencePropagation:
        return IntelligenceResiliencePropagation(
            resilience_id=result["resilience_id"],
            source_ecosystem=result["source_ecosystem"],
            propagation_targets=result["propagation_targets"],
            resilience_transfer_pct=result["resilience_transfer_pct"],
            propagation_success=result["propagation_success"],
        )
