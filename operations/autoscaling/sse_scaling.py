"""operations/autoscaling/sse_scaling — connection-count + drop-rate driven SSE scaling"""

from __future__ import annotations

import uuid

from operations.autoscaling.schemas import SSEScalingRule, ScalingDecision


class SSEScaler:
    """Generates scaling decisions for SSE connection pools."""

    def evaluate(
        self,
        rule: SSEScalingRule,
        current_connections: int,
        active_connections: int = 0,
        drop_rate: float = 0.0,
    ) -> ScalingDecision:
        decision_id = f"sse-scale-{uuid.uuid4().hex[:8]}"

        needs_up = active_connections > rule.connection_count_threshold or drop_rate > rule.drop_rate_threshold

        if needs_up:
            if current_connections >= rule.max_connections:
                return ScalingDecision(
                    decision_id=decision_id,
                    rule_id=rule.rule_id,
                    action="no_op",
                    target=rule.target_service,
                    current_count=current_connections,
                    desired_count=current_connections,
                    reason=f"Already at max connections ({rule.max_connections})",
                    explanation=f"Would scale up but constrained by max_connections={rule.max_connections}",
                )
            desired = min(current_connections + rule.scale_increment, rule.max_connections)
            return ScalingDecision(
                decision_id=decision_id,
                rule_id=rule.rule_id,
                action="scale_up",
                target=rule.target_service,
                current_count=current_connections,
                desired_count=desired,
                reason=f"Active connections {active_connections} > {rule.connection_count_threshold} or drop rate {drop_rate:.2%} > {rule.drop_rate_threshold:.2%}",
                explanation=f"Scale {rule.target_service} connections from {current_connections} to {desired}",
            )

        if active_connections < rule.connection_count_threshold // 2 and drop_rate < rule.drop_rate_threshold / 2:
            if current_connections <= rule.min_connections:
                return ScalingDecision(
                    decision_id=decision_id,
                    rule_id=rule.rule_id,
                    action="no_op",
                    target=rule.target_service,
                    current_count=current_connections,
                    desired_count=current_connections,
                    reason=f"Already at min connections ({rule.min_connections})",
                    explanation=f"Would scale down but constrained by min_connections={rule.min_connections}",
                )
            desired = max(current_connections - rule.scale_increment, rule.min_connections)
            return ScalingDecision(
                decision_id=decision_id,
                rule_id=rule.rule_id,
                action="scale_down",
                target=rule.target_service,
                current_count=current_connections,
                desired_count=desired,
                reason=f"Active connections {active_connections} and drop rate {drop_rate:.2%} are low",
                explanation=f"Scale {rule.target_service} connections from {current_connections} down to {desired}",
            )

        return ScalingDecision(
            decision_id=decision_id,
            rule_id=rule.rule_id,
            action="no_op",
            target=rule.target_service,
            current_count=current_connections,
            desired_count=current_connections,
            reason="SSE connection metrics within acceptable range",
            explanation="No scaling action required",
        )
