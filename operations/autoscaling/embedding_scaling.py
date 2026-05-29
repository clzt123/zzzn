"""operations/autoscaling/embedding_scaling — pipeline queue depth driven scaling"""

from __future__ import annotations

import uuid

from operations.autoscaling.schemas import EmbeddingPipelineRule, ScalingDecision


class EmbeddingScaler:
    """Generates scaling decisions for embedding pipelines."""

    def evaluate(
        self,
        rule: EmbeddingPipelineRule,
        current_pipelines: int,
        queue_depth: int = 0,
    ) -> ScalingDecision:
        decision_id = f"embed-scale-{uuid.uuid4().hex[:8]}"

        if queue_depth > rule.queue_depth_threshold:
            if current_pipelines >= rule.max_pipelines:
                return ScalingDecision(
                    decision_id=decision_id,
                    rule_id=rule.rule_id,
                    action="no_op",
                    target=rule.target_pipeline,
                    current_count=current_pipelines,
                    desired_count=current_pipelines,
                    reason=f"Already at max pipelines ({rule.max_pipelines})",
                    explanation=f"Would scale up but constrained by max_pipelines={rule.max_pipelines}",
                )
            desired = min(current_pipelines + rule.scale_increment, rule.max_pipelines)
            return ScalingDecision(
                decision_id=decision_id,
                rule_id=rule.rule_id,
                action="scale_up",
                target=rule.target_pipeline,
                current_count=current_pipelines,
                desired_count=desired,
                reason=f"Queue depth {queue_depth} > threshold {rule.queue_depth_threshold}",
                explanation=f"Scale {rule.target_pipeline} from {current_pipelines} to {desired} pipelines",
            )

        if queue_depth < rule.queue_depth_threshold // 2:
            if current_pipelines <= rule.min_pipelines:
                return ScalingDecision(
                    decision_id=decision_id,
                    rule_id=rule.rule_id,
                    action="no_op",
                    target=rule.target_pipeline,
                    current_count=current_pipelines,
                    desired_count=current_pipelines,
                    reason=f"Already at min pipelines ({rule.min_pipelines})",
                    explanation=f"Would scale down but constrained by min_pipelines={rule.min_pipelines}",
                )
            desired = max(current_pipelines - rule.scale_increment, rule.min_pipelines)
            return ScalingDecision(
                decision_id=decision_id,
                rule_id=rule.rule_id,
                action="scale_down",
                target=rule.target_pipeline,
                current_count=current_pipelines,
                desired_count=desired,
                reason=f"Queue depth {queue_depth} is low",
                explanation=f"Scale {rule.target_pipeline} from {current_pipelines} down to {desired} pipelines",
            )

        return ScalingDecision(
            decision_id=decision_id,
            rule_id=rule.rule_id,
            action="no_op",
            target=rule.target_pipeline,
            current_count=current_pipelines,
            desired_count=current_pipelines,
            reason="Pipeline queue depth within acceptable range",
            explanation="No scaling action required",
        )
