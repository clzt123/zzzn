"""operations/autoscaling/policy — typed scaling policies with semver versioning"""

from __future__ import annotations

import uuid
from datetime import datetime

from operations.autoscaling.schemas import (
    APIScalingRule,
    CooldownConfig,
    EmbeddingPipelineRule,
    ScalingPolicy,
    SSEScalingRule,
    WorkerScalingRule,
)


class ScalingPolicyEngine:
    """Creates and manages semver-versioned scaling policies."""

    def create_policy(
        self,
        api_rules: list[APIScalingRule] | None = None,
        sse_rules: list[SSEScalingRule] | None = None,
        worker_rules: list[WorkerScalingRule] | None = None,
        embedding_rules: list[EmbeddingPipelineRule] | None = None,
        cooldown: CooldownConfig | None = None,
        approval_required: bool = True,
    ) -> ScalingPolicy:
        policy_id = f"policy-{uuid.uuid4().hex[:8]}"
        return ScalingPolicy(
            policy_id=policy_id,
            api_rules=api_rules or [],
            sse_rules=sse_rules or [],
            worker_rules=worker_rules or [],
            embedding_rules=embedding_rules or [],
            cooldown=cooldown,
            approval_required=approval_required,
        )

    def add_api_rule(self, policy: ScalingPolicy, rule: APIScalingRule) -> None:
        policy.api_rules.append(rule)

    def add_sse_rule(self, policy: ScalingPolicy, rule: SSEScalingRule) -> None:
        policy.sse_rules.append(rule)

    def check_cooldown(self, policy: ScalingPolicy, action: str) -> bool:
        if policy.cooldown is None:
            return True
        now = datetime.utcnow()
        if action == "scale_up" and policy.cooldown.last_scale_up is not None:
            elapsed = (now - policy.cooldown.last_scale_up).total_seconds()
            return elapsed >= policy.cooldown.scale_up_cooldown_seconds
        if action == "scale_down" and policy.cooldown.last_scale_down is not None:
            elapsed = (now - policy.cooldown.last_scale_down).total_seconds()
            return elapsed >= policy.cooldown.scale_down_cooldown_seconds
        return True
