"""operations/autoscaling/api_scaling — queue-depth + latency driven API scaling"""

from __future__ import annotations

import uuid

from operations.autoscaling.schemas import APIScalingRule, ScalingDecision


class APIScaler:
    """Generates scaling decisions for API services."""

    def evaluate(
        self,
        rule: APIScalingRule,
        current_instances: int,
        queue_depth: int = 0,
        avg_latency_ms: float = 0.0,
    ) -> ScalingDecision:
        decision_id = f"api-scale-{uuid.uuid4().hex[:8]}"

        if queue_depth > rule.queue_depth_threshold or avg_latency_ms > rule.latency_threshold_ms:
            if current_instances >= rule.max_instances:
                return ScalingDecision(
                    decision_id=decision_id,
                    rule_id=rule.rule_id,
                    action="no_op",
                    target=rule.target_service,
                    current_count=current_instances,
                    desired_count=current_instances,
                    reason=f"Already at max instances ({rule.max_instances})",
                    explanation=f"Would scale up but constrained by max_instances={rule.max_instances}",
                )

            desired = min(current_instances + rule.scale_increment, rule.max_instances)
            return ScalingDecision(
                decision_id=decision_id,
                rule_id=rule.rule_id,
                action="scale_up",
                target=rule.target_service,
                current_count=current_instances,
                desired_count=desired,
                reason=f"Queue depth {queue_depth} > {rule.queue_depth_threshold} or latency {avg_latency_ms}ms > {rule.latency_threshold_ms}ms",
                explanation=f"Scale {rule.target_service} from {current_instances} to {desired} instances",
            )

        if queue_depth < rule.queue_depth_threshold // 2 and avg_latency_ms < rule.latency_threshold_ms // 2:
            if current_instances <= rule.min_instances:
                return ScalingDecision(
                    decision_id=decision_id,
                    rule_id=rule.rule_id,
                    action="no_op",
                    target=rule.target_service,
                    current_count=current_instances,
                    desired_count=current_instances,
                    reason=f"Already at min instances ({rule.min_instances})",
                    explanation=f"Would scale down but constrained by min_instances={rule.min_instances}",
                )

            desired = max(current_instances - rule.scale_increment, rule.min_instances)
            return ScalingDecision(
                decision_id=decision_id,
                rule_id=rule.rule_id,
                action="scale_down",
                target=rule.target_service,
                current_count=current_instances,
                desired_count=desired,
                reason=f"Queue depth {queue_depth} and latency {avg_latency_ms}ms are low",
                explanation=f"Scale {rule.target_service} from {current_instances} down to {desired} instances",
            )

        return ScalingDecision(
            decision_id=decision_id,
            rule_id=rule.rule_id,
            action="no_op",
            target=rule.target_service,
            current_count=current_instances,
            desired_count=current_instances,
            reason="Metrics within acceptable range",
            explanation="No scaling action required",
        )
