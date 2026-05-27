"""cognitive/decision/confidence_ranker — confidence-weighted ranking of decision alternatives"""

from __future__ import annotations

import uuid

from cognitive.decision.schemas import CognitiveDecision, ConfidenceBreakdown


class ConfidenceWeightedRanker:
    """Ranks decision candidates by confidence weighting, decomposing confidence into factors."""

    def rank(
        self,
        candidates: list[dict] | None = None,
        confidence_data: dict | None = None,
    ) -> list[dict]:
        candidates = candidates or []
        confidence_data = confidence_data or {}

        data_quality = confidence_data.get("data_quality", 70.0)
        model_certainty = confidence_data.get("model_certainty", 70.0)
        historical_accuracy = confidence_data.get("historical_accuracy", 70.0)
        environmental_stability = confidence_data.get("environmental_stability", 70.0)

        composite_confidence = (
            data_quality * 0.30
            + model_certainty * 0.25
            + historical_accuracy * 0.25
            + environmental_stability * 0.20
        )

        ranked: list[dict] = []
        for candidate in candidates:
            base_score = candidate.get("base_score", 50.0)
            confidence_weight = composite_confidence / 100.0
            weighted_score = base_score * confidence_weight

            ranked.append({
                **candidate,
                "weighted_score": round(weighted_score, 2),
                "confidence_weight": round(confidence_weight, 4),
                "composite_confidence": round(composite_confidence, 2),
            })

        ranked.sort(key=lambda x: x.get("weighted_score", 0), reverse=True)
        return ranked

    def breakdown(self, decision_ref: str, confidence_data: dict | None = None) -> ConfidenceBreakdown:
        confidence_data = confidence_data or {}

        data_quality = confidence_data.get("data_quality", 70.0)
        model_certainty = confidence_data.get("model_certainty", 70.0)
        historical_accuracy = confidence_data.get("historical_accuracy", 70.0)
        environmental_stability = confidence_data.get("environmental_stability", 70.0)

        composite = (
            data_quality * 0.30
            + model_certainty * 0.25
            + historical_accuracy * 0.25
            + environmental_stability * 0.20
        )

        return ConfidenceBreakdown(
            breakdown_id=f"CB-{uuid.uuid4().hex[:8]}",
            decision_ref=decision_ref,
            data_quality_score=data_quality,
            model_certainty=model_certainty,
            historical_accuracy=historical_accuracy,
            environmental_stability=environmental_stability,
            composite_confidence=round(composite, 2),
        )

    def to_decision(self, entry: dict, rank: int) -> CognitiveDecision:
        decision_id = f"CD-DEC-{uuid.uuid4().hex[:8]}"
        return CognitiveDecision(
            decision_id=decision_id,
            decision_type="ranking",
            decision_label=f"Confidence-Ranked #{rank}: {entry.get('name', 'unknown')}",
            inputs_summary=f"Weighted score={entry.get('weighted_score', 0):.1f}, Confidence={entry.get('composite_confidence', 0):.1f}",
            selected_option=entry.get("name", "none"),
            confidence=entry.get("composite_confidence", 50.0),
            rationale=f"Ranked #{rank} with weighted score {entry.get('weighted_score', 0):.1f}",
            lineage_ref=f"{decision_id}-lineage",
        )
