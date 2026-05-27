"""operations/cost/efficiency — GPU/CPU utilization scoring"""

from __future__ import annotations

import uuid

from operations.cost.schemas import EfficiencyScore


class EfficiencyScorer:
    """Scores resource utilization efficiency with letter grades."""

    def score(
        self,
        resource_type: str,
        avg_utilization_pct: float,
        peak_utilization_pct: float = 0.0,
    ) -> EfficiencyScore:
        score_id = f"eff-{uuid.uuid4().hex[:8]}"

        # Efficiency = avg / peak weighted, penalize low utilization
        if peak_utilization_pct > 0:
            consistency = avg_utilization_pct / peak_utilization_pct
        else:
            consistency = 0.0

        efficiency = avg_utilization_pct * 0.6 + consistency * 100 * 0.4
        efficiency = min(100.0, max(0.0, efficiency))

        if efficiency >= 90:
            grade = "A"
        elif efficiency >= 75:
            grade = "B"
        elif efficiency >= 50:
            grade = "C"
        elif efficiency >= 30:
            grade = "D"
        else:
            grade = "F"

        return EfficiencyScore(
            score_id=score_id,
            resource_type=resource_type,
            avg_utilization_pct=round(avg_utilization_pct, 2),
            peak_utilization_pct=round(peak_utilization_pct, 2),
            efficiency_score=round(efficiency, 2),
            grade=grade,
        )
