"""governance/mesh/propagation — policy propagation across regions"""

from __future__ import annotations

import uuid
from datetime import datetime

from governance.mesh.schemas import DistributedPolicy


class PolicyPropagator:
    """Propagates policies from a source region to target regions."""

    def __init__(self) -> None:
        self._policies: dict[str, DistributedPolicy] = {}

    def propagate(
        self,
        policy_id: str,
        source_region: str,
        target_regions: list[str],
    ) -> DistributedPolicy:
        """Propagate a policy from source to target regions.

        If the policy already exists it is updated; otherwise a new one is created.
        """
        if policy_id in self._policies:
            policy = self._policies[policy_id]
            # Merge new target regions into existing
            for region in target_regions:
                if region not in policy.propagated_regions:
                    policy.propagated_regions.append(region)
            policy.version += 1
        else:
            policy = DistributedPolicy(
                policy_id=policy_id,
                policy_name=policy_id,
                source_region=source_region,
                propagated_regions=list(target_regions),
                version=1,
            )
            self._policies[policy_id] = policy

        return policy

    def get_propagation_status(self, policy_id: str) -> dict[str, bool]:
        """Return propagation status keyed by region."""
        policy = self._policies.get(policy_id)
        if policy is None:
            return {}
        return {region: True for region in policy.propagated_regions}

    def get_policy(self, policy_id: str) -> DistributedPolicy | None:
        return self._policies.get(policy_id)
