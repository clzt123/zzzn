"""optimization/workload_balancer â?load distribution recommendations"""

from __future__ import annotations

import uuid

from operations.optimization.schemas import WorkloadBalancingRec


class WorkloadBalancingRecommender:
    """Recommends workload redistribution for better balance."""

    def analyze(
        self,
        workload_id: str,
        current_distribution: dict[str, float],
    ) -> WorkloadBalancingRec:
        rid = f"workload-opt-{uuid.uuid4().hex[:8]}"

        if not current_distribution:
            return WorkloadBalancingRec(
                recommendation_id=rid,
                target=workload_id,
                expected_improvement_pct=0.0,
            )

        n = len(current_distribution)
        ideal = 1.0 / n if n > 0 else 0.0
        recommended = {k: ideal for k in current_distribution}

        # Measure imbalance
        imbalance = sum(abs(v - ideal) for v in current_distribution.values())
        max_imbalance = (n - 1) * ideal * 2 if n > 1 else 0
        improvement = (imbalance / max_imbalance * 50) if max_imbalance > 0 else 0.0

        return WorkloadBalancingRec(
            recommendation_id=rid,
            target=workload_id,
            current_distribution=current_distribution,
            recommended_distribution=recommended,
            current_state=f"Distribution: {current_distribution}",
            recommended_state=f"Balanced: {recommended}",
            expected_improvement_pct=round(improvement, 2),
            confidence=0.8,
        )
