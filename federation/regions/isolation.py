"""federation/regions/isolation — region isolation management"""

from __future__ import annotations

import uuid
from datetime import datetime

from federation.regions.schemas import RegionIsolationPolicy


class RegionIsolator:
    """Isolates and restores regions for safety and maintenance."""

    def __init__(self) -> None:
        self._isolations: dict[str, RegionIsolationPolicy] = {}

    def isolate(
        self,
        region_id: str,
        reason: str = "",
        level: str = "full",
        initiated_by: str = "auto",
    ) -> RegionIsolationPolicy:
        policy = RegionIsolationPolicy(
            policy_id=f"ISO-{uuid.uuid4().hex[:8]}",
            region_id=region_id,
            isolation_level=level,  # type: ignore[arg-type]
            reason=reason,
            initiated_by=initiated_by,
            auto_isolate=initiated_by == "auto",
        )
        self._isolations[region_id] = policy
        return policy

    def restore(self, region_id: str) -> RegionIsolationPolicy:
        policy = self._isolations.get(region_id, RegionIsolationPolicy(
            policy_id=f"ISO-{uuid.uuid4().hex[:8]}",
            region_id=region_id,
            isolation_level="full",
            reason="restored (was not isolated)",
        ))
        policy.restored_at = datetime.utcnow()
        policy.isolation_level = "read_only"  # restored regions are read_only
        return policy

    def is_isolated(self, region_id: str) -> bool:
        policy = self._isolations.get(region_id)
        return policy is not None and policy.restored_at is None
