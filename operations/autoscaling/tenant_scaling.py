"""operations/autoscaling/tenant_scaling — per-factory scaling profiles"""

from __future__ import annotations

import uuid
from typing import Literal

from operations.autoscaling.schemas import TenantAwareScaling


class TenantAwareScaler:
    """Manages per-tenant scaling profiles with priority-based resource allocation."""

    def create_profile(
        self,
        tenant_id: str,
        priority: Literal["critical", "high", "normal", "low"] = "normal",
        min_instances: int = 1,
        max_instances: int = 5,
        burst_capacity: int = 0,
    ) -> TenantAwareScaling:
        return TenantAwareScaling(
            profile_id=f"tenant-profile-{uuid.uuid4().hex[:8]}",
            tenant_id=tenant_id,
            priority=priority,
            min_instances=min_instances,
            max_instances=max_instances,
            burst_capacity=burst_capacity,
        )

    def priority_score(self, profile: TenantAwareScaling) -> int:
        scores: dict[str, int] = {"critical": 100, "high": 50, "normal": 10, "low": 0}
        return scores.get(profile.priority, 10)

    def sort_by_priority(self, profiles: list[TenantAwareScaling]) -> list[TenantAwareScaling]:
        return sorted(profiles, key=self.priority_score, reverse=True)

    def allocate_resources(
        self,
        profiles: list[TenantAwareScaling],
        total_instances: int,
    ) -> dict[str, int]:
        sorted_profiles = self.sort_by_priority(profiles)
        allocation: dict[str, int] = {}
        remaining = total_instances

        for profile in sorted_profiles:
            alloc = min(profile.min_instances, remaining)
            allocation[profile.tenant_id] = alloc
            remaining -= alloc

        for profile in sorted_profiles:
            if remaining <= 0:
                break
            extra = min(profile.max_instances - allocation[profile.tenant_id], remaining)
            allocation[profile.tenant_id] += extra
            remaining -= extra

        return allocation
