"""operations/reliability/rca_accuracy — RCA accuracy scoring"""

from __future__ import annotations

from operations.reliability.schemas import RCAAccuracyMetrics


class RCAAccuracyScorer:
    """Scores RCA accuracy based on correct vs total analyses."""

    def score(
        self,
        total_analyses: int,
        correct_root_causes: int,
        partial_matches: int = 0,
        human_overrides: int = 0,
    ) -> RCAAccuracyMetrics:
        if total_analyses == 0:
            return RCAAccuracyMetrics(
                accuracy_score=100.0,
                total_analyses=0,
                correct_root_causes=0,
                partial_matches=0,
                human_overrides=0,
            )

        # Partial matches count as 0.5 correct
        effective_correct = correct_root_causes + partial_matches * 0.5
        accuracy_score = (effective_correct / total_analyses) * 100.0
        accuracy_score = round(min(100.0, accuracy_score), 2)

        return RCAAccuracyMetrics(
            accuracy_score=accuracy_score,
            total_analyses=total_analyses,
            correct_root_causes=correct_root_causes,
            partial_matches=partial_matches,
            human_overrides=human_overrides,
        )
