from __future__ import annotations

from typing import Any

from .schemas import HumanFeedbackCorrelation


class HumanFeedbackCorrelator:
    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}
        feedback_labels: list[str] = data.get("feedback_labels", [])
        feedback_samples: int = data.get("feedback_samples", len(feedback_labels))
        correlation_strength: float = data.get("correlation_strength", 0.0)

        if feedback_samples > 0 and correlation_strength == 0.0:
            correlation_strength = min(1.0, feedback_samples / 100.0)

        if feedback_samples == 0 and len(feedback_labels) > 0:
            feedback_samples = len(feedback_labels)

        correlation_score: float = correlation_strength

        return {
            "feedback_samples": feedback_samples,
            "correlation_score": correlation_score,
            "feedback_labels": feedback_labels,
            "correlation_strength": correlation_strength,
        }

    def to_schema(self, result: dict[str, Any]) -> HumanFeedbackCorrelation:
        return HumanFeedbackCorrelation(
            feedback_samples=result.get("feedback_samples", 0),
            correlation_score=result.get("correlation_score", 0.0),
            feedback_labels=result.get("feedback_labels", []),
            correlation_strength=result.get("correlation_strength", 0.0),
        )
