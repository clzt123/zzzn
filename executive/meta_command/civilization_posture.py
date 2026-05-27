"""Long-Horizon Civilization Posture Analyzer — evaluates long-term civilization stability."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from executive.meta_command.schemas import LongHorizonCivilizationPosture


class LongHorizonCivilizationPostureAnalyzer:
    """Analyzes long-horizon civilization posture across multiple dimensions."""

    def analyze(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyze civilization posture data and return computed metrics.

        Args:
            data: Dict with optional keys: posture_id, posture_dimensions,
                  long_term_stability, posture_trend, posture_assessed_at.

        Returns:
            Dict with computed posture metrics.
        """
        if data is None:
            data = {}

        posture_id = data.get("posture_id", None)
        posture_dimensions: list[str] = list(data.get("posture_dimensions", []))
        long_term_stability = float(data.get("long_term_stability", 0.0))
        posture_trend = str(data.get("posture_trend", "STABLE"))
        posture_assessed_at = data.get(
            "posture_assessed_at", datetime.utcnow()
        )

        # Auto-compute long-term stability from dimension count
        if "posture_dimensions" in data:
            dim_count = len(posture_dimensions)
            if dim_count > 0:
                long_term_stability = min(100.0, dim_count * 15.0)

        # Auto-derive trend from stability
        if ("long_term_stability" in data or "posture_dimensions" in data) and "posture_trend" not in data:
            lts = long_term_stability
            if lts >= 80:
                posture_trend = "STRENGTHENING"
            elif lts >= 50:
                posture_trend = "STABLE"
            elif lts >= 20:
                posture_trend = "WEAKENING"
            else:
                posture_trend = "CRITICAL"

        if isinstance(posture_assessed_at, str):
            posture_assessed_at = datetime.utcnow()

        return {
            "posture_id": posture_id or "EMC-POS-0001",
            "posture_dimensions": posture_dimensions,
            "long_term_stability": round(long_term_stability, 2),
            "posture_trend": posture_trend,
            "posture_assessed_at": posture_assessed_at,
        }

    def to_schema(
        self, data: dict[str, Any] | None = None
    ) -> LongHorizonCivilizationPosture:
        """Convert analysis result dict to a LongHorizonCivilizationPosture schema.

        Args:
            data: Raw analysis data.

        Returns:
            LongHorizonCivilizationPosture instance.
        """
        result = self.analyze(data)
        return LongHorizonCivilizationPosture(**result)
