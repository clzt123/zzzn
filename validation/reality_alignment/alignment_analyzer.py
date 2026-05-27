from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any, Optional

from .schemas import OperationalAlignmentMetrics


class OperationalAlignmentAnalyzer:
    """Analyzes operational alignment and identifies misalignment gaps."""

    PREFIX = "RVA"

    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        data = data or {}
        score = data.get("alignment_score", 0.76)
        gaps = data.get("misalignment_gaps", [])
        velocity = data.get("correction_velocity", 0.68)

        raw = f"{score}{gaps}{velocity}"
        align_hash = hashlib.sha256(raw.encode()).hexdigest()

        return {
            "alignment_id": f"{self.PREFIX}-OA-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}",
            "alignment_score": min(max(float(score), 0.0), 1.0),
            "misalignment_gaps": list(gaps) if gaps else [],
            "correction_velocity": min(max(float(velocity), 0.0), 1.0),
            "alignment_hash": align_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> OperationalAlignmentMetrics:
        return OperationalAlignmentMetrics(**result)
