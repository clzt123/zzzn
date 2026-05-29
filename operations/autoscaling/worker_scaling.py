"""operations/autoscaling/worker_scaling — token-throughput + backlog driven worker scaling"""

from __future__ import annotations

import uuid

from operations.autoscaling.schemas import WorkerScalingRule, ScalingDecision


class WorkerScaler:
    """Generates scaling decisions for worker pools."""

    def evaluate(
        self,
        rule: WorkerScalingRule,
        current_workers: int,
        backlog_depth: int = 0,
        current_throughput: int = 0,
    ) -> ScalingDecision:
        decision_id = f"worker-scale-{uuid.uuid4().hex[:8]}"

        needs_up = backlog_depth > rule.backlog_threshold or current_throughput < rule.throughput_threshold

        if needs_up:
            if current_workers >= rule.max_workers:
                return ScalingDecision(
                    decision_id=decision_id,
                    rule_id=rule.rule_id,
                    action="no_op",
                    target=rule.target_service,
                    current_count=current_workers,
                    desired_count=current_workers,
                    reason=f"Already at max workers ({rule.max_workers})",
                    explanation=f"Would scale up but constrained by max_workers={rule.max_workers}",
                )
            desired = min(current_workers + rule.scale_increment, rule.max_workers)
            return ScalingDecision(
                decision_id=decision_id,
                rule_id=rule.rule_id,
                action="scale_up",
                target=rule.target_service,
                current_count=current_workers,
                desired_count=desired,
                reason=f"Backlog {backlog_depth} > {rule.backlog_threshold} or throughput {current_throughput} < {rule.throughput_threshold}",
                explanation=f"Scale {rule.target_service} workers from {current_workers} to {desired}",
            )

        if backlog_depth < rule.backlog_threshold // 2 and current_throughput > rule.throughput_threshold * 2:
            if current_workers <= rule.min_workers:
                return ScalingDecision(
                    decision_id=decision_id,
                    rule_id=rule.rule_id,
                    action="no_op",
                    target=rule.target_service,
                    current_count=current_workers,
                    desired_count=current_workers,
                    reason=f"Already at min workers ({rule.min_workers})",
                    explanation=f"Would scale down but constrained by min_workers={rule.min_workers}",
                )
            desired = max(current_workers - rule.scale_increment, rule.min_workers)
            return ScalingDecision(
                decision_id=decision_id,
                rule_id=rule.rule_id,
                action="scale_down",
                target=rule.target_service,
                current_count=current_workers,
                desired_count=desired,
                reason=f"Backlog {backlog_depth} and throughput {current_throughput} are healthy",
                explanation=f"Scale {rule.target_service} workers from {current_workers} down to {desired}",
            )

        return ScalingDecision(
            decision_id=decision_id,
            rule_id=rule.rule_id,
            action="no_op",
            target=rule.target_service,
            current_count=current_workers,
            desired_count=current_workers,
            reason="Worker metrics within acceptable range",
            explanation="No scaling action required",
        )
