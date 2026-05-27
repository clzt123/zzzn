from __future__ import annotations

from typing import Any

from .schemas import RealityConsistencyScore


class RealityConsistencyScorer:
    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}
        signal_consistency: float = data.get("signal_consistency", 0.9)
        feedback_consistency: float = data.get("feedback_consistency", 0.9)
        drift_alignment: float = data.get("drift_alignment", 0.9)

        overall_consistency: float = (signal_consistency + feedback_consistency + drift_alignment) / 3.0

        return {
            "overall_consistency": overall_consistency,
            "signal_consistency": signal_consistency,
            "feedback_consistency": feedback_consistency,
            "drift_alignment": drift_alignment,
        }

    def to_schema(self, result: dict[str, Any]) -> RealityConsistencyScore:
        return RealityConsistencyScore(
            overall_consistency=result.get("overall_consistency", 0.0),
            signal_consistency=result.get("signal_consistency", 0.0),
            feedback_consistency=result.get("feedback_consistency", 0.0),
            drift_alignment=result.get("drift_alignment", 0.0),
        )
