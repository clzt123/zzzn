"""security/cognitive/drift_scorer — behavioral drift security scoring engine"""

from __future__ import annotations

import uuid

from common.security.cognitive.schemas import BehavioralDriftScore


class BehavioralDriftScorer:
    """Scores behavioral drift for models and systems to detect anomalous patterns."""

    def score(self, data: dict | None = None) -> dict:
        data = data or {}
        entity = data.get("entity_type", "model")
        baseline = data.get("baseline_ref", "")
        current_metrics = data.get("current_metrics", {})
        baseline_metrics = data.get("baseline_metrics", {})

        deviation_sum = 0.0
        count = 0
        for key in current_metrics:
            if key in baseline_metrics and baseline_metrics[key] != 0:
                deviation_sum += abs(current_metrics[key] - baseline_metrics[key]) / baseline_metrics[key] * 100
                count += 1

        avg_deviation = deviation_sum / count if count > 0 else 0.0
        severity = "critical" if avg_deviation > 50 else "elevated" if avg_deviation > 20 else "normal"
        intervention = avg_deviation > 20

        return {
            "entity_type": entity,
            "baseline_ref": baseline,
            "current_deviation_pct": round(avg_deviation, 2),
            "drift_severity": severity,
            "requires_intervention": intervention,
        }

    def to_schema(self, result: dict) -> BehavioralDriftScore:
        return BehavioralDriftScore(
            drift_id=f"CS-BDS-{uuid.uuid4().hex[:8]}",
            entity_type=result.get("entity_type", "model"),
            baseline_ref=result.get("baseline_ref", ""),
            current_deviation_pct=result.get("current_deviation_pct", 0.0),
            drift_severity=result.get("drift_severity", "normal"),
            requires_intervention=result.get("requires_intervention", False),
        )
