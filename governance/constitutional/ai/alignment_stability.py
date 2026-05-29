"""AlignmentStabilityAnalyzer — scores alignment and detects drift."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from governance.constitutional.ai.schemas import AlignmentStability


class AlignmentStabilityAnalyzer:
    """Analyzes constitutional alignment stability and drift detection."""

    def analyze(self, data: dict[str, Any]) -> dict[str, Any]:
        """Analyze alignment stability of a constitution.

        Parameters
        ----------
        data : dict
            Expected keys:
            - constitution_ref (str)
            - alignment_score (float)
            - drift_detected (bool, default False)
            - stability_margin (float, default 0.0)

        Returns
        -------
        dict[str, Any]
        """
        alignment_score: float = float(data.get("alignment_score", 0.0))
        stability_margin: float = float(data.get("stability_margin", 0.0))

        # Detect drift when alignment drops below stability margin
        drift_detected: bool = bool(data.get("drift_detected", False))
        if not drift_detected and alignment_score < stability_margin:
            drift_detected = True

        return {
            "constitution_ref": data.get("constitution_ref", ""),
            "alignment_score": alignment_score,
            "drift_detected": drift_detected,
            "stability_margin": stability_margin,
            "assessed_at": datetime.utcnow(),
        }

    def to_schema(self, result: dict[str, Any]) -> AlignmentStability:
        """Convert a result dict into an AlignmentStability model."""
        return AlignmentStability(**result)
