"""operations/degradation/policy — semver-versioned degradation policies"""

from __future__ import annotations

import uuid

from operations.degradation.schemas import DegradationPolicy


class DegradationPolicyRegistry:
    """Creates and manages versioned degradation policies."""

    def create(
        self,
        max_degradation_level: int = 3,
        auto_degrade: bool = True,
        require_approval: bool = True,
        cooldown_minutes: int = 5,
        allowed_states: list[str] | None = None,
    ) -> DegradationPolicy:
        return DegradationPolicy(
            policy_id=f"degrade-policy-{uuid.uuid4().hex[:8]}",
            max_degradation_level=max_degradation_level,
            auto_degrade=auto_degrade,
            require_approval=require_approval,
            cooldown_minutes=cooldown_minutes,
            allowed_states=allowed_states or [],
        )

    def allows_state(self, policy: DegradationPolicy, state: str) -> bool:
        if not policy.allowed_states:
            return True
        return state in policy.allowed_states
