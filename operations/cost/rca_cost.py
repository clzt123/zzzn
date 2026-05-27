"""operations/cost/rca_cost — cost per successful root-cause analysis"""

from __future__ import annotations

import uuid

from operations.cost.schemas import RCACostAnalysis


class RCACostAnalyzer:
    """Analyzes cost efficiency of root-cause analysis operations."""

    def analyze(
        self,
        total_rca_attempts: int = 0,
        successful_rcas: int = 0,
        total_token_cost: float = 0.0,
    ) -> RCACostAnalysis:
        analysis_id = f"rca-cost-{uuid.uuid4().hex[:8]}"

        if successful_rcas == 0:
            return RCACostAnalysis(
                analysis_id=analysis_id,
                total_rca_attempts=total_rca_attempts,
                successful_rcas=successful_rcas,
                total_token_cost=total_token_cost,
                cost_per_successful_rca=0.0,
                efficiency_ratio=0.0,
            )

        cost_per_successful = total_token_cost / successful_rcas
        efficiency_ratio = successful_rcas / total_rca_attempts if total_rca_attempts > 0 else 0.0

        return RCACostAnalysis(
            analysis_id=analysis_id,
            total_rca_attempts=total_rca_attempts,
            successful_rcas=successful_rcas,
            total_token_cost=round(total_token_cost, 4),
            cost_per_successful_rca=round(cost_per_successful, 4),
            efficiency_ratio=round(efficiency_ratio, 4),
        )
