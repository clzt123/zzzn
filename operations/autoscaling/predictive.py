"""operations/autoscaling/predictive — workload prediction for pre-scaling"""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta

from operations.autoscaling.schemas import ScalingDecision


class PredictiveScaler:
    """Predicts future workload and generates pre-scaling recommendations."""

    def predict(
        self,
        target: str,
        current_count: int,
        historical_load: list[float] | None = None,
        lookahead_minutes: int = 15,
    ) -> ScalingDecision:
        decision_id = f"pred-{uuid.uuid4().hex[:8]}"

        if not historical_load or len(historical_load) < 3:
            return ScalingDecision(
                decision_id=decision_id,
                rule_id="predictive-default",
                action="no_op",
                target=target,
                current_count=current_count,
                desired_count=current_count,
                reason="Insufficient historical data for prediction",
                explanation="Need at least 3 data points for trend analysis",
            )

        # Simple linear trend from last N points
        recent = historical_load[-5:] if len(historical_load) >= 5 else historical_load
        avg_load = sum(recent) / len(recent)
        trend = (recent[-1] - recent[0]) / max(len(recent) - 1, 1)

        projected_load = avg_load + trend * (lookahead_minutes / 5)
        desired = max(1, int(projected_load * current_count / max(avg_load, 0.01)))

        if desired > current_count:
            action = "scale_up"
            reason = f"Predicted load increase: {avg_load:.2f} -> {projected_load:.2f}"
        elif desired < current_count:
            action = "scale_down"
            reason = f"Predicted load decrease: {avg_load:.2f} -> {projected_load:.2f}"
        else:
            action = "no_op"
            reason = "Load stable, no pre-scaling needed"
            desired = current_count

        return ScalingDecision(
            decision_id=decision_id,
            rule_id="predictive-default",
            action=action,
            target=target,
            current_count=current_count,
            desired_count=desired,
            reason=reason,
            explanation=f"Linear trend projection: avg_load={avg_load:.2f}, trend={trend:.4f}/interval, {lookahead_minutes}min lookahead",
        )
