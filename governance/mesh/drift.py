"""governance/mesh/drift — policy drift detection between regions"""

from __future__ import annotations

import uuid
from datetime import datetime

from governance.mesh.schemas import PolicyDriftDetection


class PolicyDriftDetector:
    """Detects policy drift between regions."""

    def __init__(self) -> None:
        self._drifts: dict[str, PolicyDriftDetection] = {}

    def detect(
        self,
        region_a: str,
        region_b: str,
        policy_id: str,
        versions_a: dict | None = None,
        versions_b: dict | None = None,
    ) -> PolicyDriftDetection:
        """Detect drift for a specific policy between two regions.

        Compares version dictionaries and computes divergence_score.
        """
        versions_a = versions_a or {}
        versions_b = versions_b or {}

        # Determine drift type based on what differs
        ver_a = versions_a.get("version", 1)
        ver_b = versions_b.get("version", 1)
        content_a = versions_a.get("content_hash", "")
        content_b = versions_b.get("content_hash", "")

        if ver_a != ver_b:
            drift_type = "version"
            divergence = min(1.0, abs(ver_a - ver_b) / max(ver_a, ver_b, 1))
        elif content_a != content_b:
            drift_type = "content"
            divergence = 0.5 if content_a and content_b else 0.8
        elif versions_a.get("enforcement") != versions_b.get("enforcement"):
            drift_type = "enforcement"
            divergence = 0.7
        else:
            drift_type = "interpretation"
            divergence = 0.3

        drift_id = f"DRIFT-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        detection = PolicyDriftDetection(
            drift_id=drift_id,
            policy_id=policy_id,
            region_a=region_a,
            region_b=region_b,
            drift_type=drift_type,
            divergence_score=round(divergence, 4),
        )
        self._drifts[drift_id] = detection
        return detection

    def detect_all(
        self,
        policies_by_region: dict[str, dict[str, dict]],
    ) -> list[PolicyDriftDetection]:
        """Detect drift for all policies across all region pairs.

        Args:
            policies_by_region: {region: {policy_id: version_info}}
        """
        results: list[PolicyDriftDetection] = []
        regions = list(policies_by_region.keys())

        for i in range(len(regions)):
            for j in range(i + 1, len(regions)):
                region_a = regions[i]
                region_b = regions[j]
                policies_a = policies_by_region.get(region_a, {})
                policies_b = policies_by_region.get(region_b, {})

                all_policy_ids = set(policies_a.keys()) | set(policies_b.keys())
                for policy_id in all_policy_ids:
                    detection = self.detect(
                        region_a=region_a,
                        region_b=region_b,
                        policy_id=policy_id,
                        versions_a=policies_a.get(policy_id, {}),
                        versions_b=policies_b.get(policy_id, {}),
                    )
                    results.append(detection)

        return results

    def get_drift(self, drift_id: str) -> PolicyDriftDetection | None:
        return self._drifts.get(drift_id)
