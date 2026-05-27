"""Long-Horizon Resilience Posture Analyzer -- assesses long-term resilience posture."""

from __future__ import annotations

import hashlib
from datetime import datetime
from typing import Any
from uuid import uuid4

from executive.continuum_command.schemas import LongHorizonResiliencePosture


class LongHorizonResiliencePostureAnalyzer:
    """Analyzes long-horizon resilience posture across multiple dimensions."""

    def analyze(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyze resilience posture data and return computed metrics.

        Args:
            data: Dict with optional keys: posture_id, resilience_dimensions,
                  long_term_resilience, posture_trend, posture_assessed_at.

        Returns:
            Dict with computed resilience posture metrics.
        """
        if data is None:
            data = {}

        posture_id = str(data.get("posture_id", f"ECCX-LHR-{uuid4().hex[:8]}"))
        dimensions: list[str] = list(data.get("resilience_dimensions", []))
        long_term_resilience = float(data.get("long_term_resilience", 0.0))
        posture_trend = str(data.get("posture_trend", "STABLE"))
        assessed_at = data.get("posture_assessed_at", datetime.utcnow())

        # Compute long-term resilience from dimensions
        if len(dimensions) > 0 and long_term_resilience == 0.0:
            # Each dimension contributes to baseline
            long_term_resilience = min(100.0, len(dimensions) * 15.0)
        elif len(dimensions) == 0:
            long_term_resilience = max(long_term_resilience, 0.0)

        # Determine posture trend
        if long_term_resilience >= 80:
            posture_trend = "IMPROVING"
        elif long_term_resilience >= 50:
            posture_trend = "STABLE"
        elif long_term_resilience >= 25:
            posture_trend = "DECLINING"
        else:
            posture_trend = "CRITICAL"

        long_term_resilience = min(100.0, max(0.0, long_term_resilience))

        # Compute integrity hash
        payload = (
            f"{posture_id}:{len(dimensions)}:{long_term_resilience:.2f}:{posture_trend}"
        )
        posture_hash = hashlib.sha256(payload.encode()).hexdigest()

        return {
            "posture_id": posture_id,
            "resilience_dimensions": dimensions,
            "long_term_resilience": round(long_term_resilience, 2),
            "posture_trend": posture_trend,
            "posture_assessed_at": assessed_at,
            "posture_hash": posture_hash,
        }

    def to_schema(
        self, data: dict[str, Any] | None = None
    ) -> LongHorizonResiliencePosture:
        """Convert analysis result dict to a LongHorizonResiliencePosture schema.

        Args:
            data: Raw analysis data.

        Returns:
            LongHorizonResiliencePosture instance.
        """
        if data is None:
            data = {}
        result = self.analyze(data)
        schema_fields = {
            "posture_id": result["posture_id"],
            "resilience_dimensions": result["resilience_dimensions"],
            "long_term_resilience": result["long_term_resilience"],
            "posture_trend": result["posture_trend"],
            "posture_assessed_at": result["posture_assessed_at"],
        }
        return LongHorizonResiliencePosture(**schema_fields)
