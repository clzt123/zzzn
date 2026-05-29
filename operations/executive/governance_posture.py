"""executive/governance_posture â?6-category AI governance posture scoring"""

from __future__ import annotations

from operations.executive.schemas import AIGovernancePosture


class GovernancePostureScorer:
    """Scores AI governance posture across 6 categories for executive reporting."""

    def score(
        self,
        schema_compliance: float = 100.0,
        cross_layer_isolation: float = 100.0,
        observability_coverage: float = 100.0,
        rollback_readiness: float = 100.0,
        prompt_versioning: float = 100.0,
        payload_typing: float = 100.0,
    ) -> AIGovernancePosture:
        categories = [
            schema_compliance,
            cross_layer_isolation,
            observability_coverage,
            rollback_readiness,
            prompt_versioning,
            payload_typing,
        ]
        overall = sum(categories) / len(categories)

        if overall >= 90.0:
            posture_level = "excellent"
        elif overall >= 75.0:
            posture_level = "good"
        elif overall >= 50.0:
            posture_level = "fair"
        else:
            posture_level = "poor"

        return AIGovernancePosture(
            schema_compliance=round(schema_compliance, 2),
            cross_layer_isolation=round(cross_layer_isolation, 2),
            observability_coverage=round(observability_coverage, 2),
            rollback_readiness=round(rollback_readiness, 2),
            prompt_versioning=round(prompt_versioning, 2),
            payload_typing=round(payload_typing, 2),
            overall_posture=round(overall, 2),
            posture_level=posture_level,
        )
