"""risk/civilization/fragmentation_detector — governance fragmentation detection across regions"""

from __future__ import annotations

import uuid

from risk.civilization.schemas import GovernanceFragmentationDetection

PREFIX = "RCV"


class GovernanceFragmentationDetector:
    """Detects governance fragmentation from conflicting policies across monitored regions."""

    def detect(self, data: dict | None = None) -> dict:
        data = data or {}

        regions = data.get("regions", [])
        policies = data.get("policies", {})
        cohesion_override = data.get("cohesion_override", None)

        if isinstance(regions, int):
            num_regions = regions
        elif isinstance(regions, list):
            num_regions = len(regions)
        else:
            num_regions = 0

        # Count conflicting policies
        conflicting = 0
        if isinstance(policies, dict):
            for region_name, policy_list in policies.items():
                if isinstance(policy_list, list):
                    conflicting += len(policy_list)

        # Fragmentation index: more conflicting policies in more regions = higher
        if num_regions > 0:
            fragmentation_index = min(100.0, round((conflicting / num_regions) * 25.0, 2))
        else:
            fragmentation_index = 0.0

        # Cohesion score: inverse of fragmentation
        if cohesion_override is not None:
            cohesion = float(cohesion_override)
        else:
            cohesion = max(0.0, 100.0 - fragmentation_index)

        # Fragmentation trend
        if fragmentation_index > 60:
            trend = "accelerating"
        elif fragmentation_index > 30:
            trend = "increasing"
        elif fragmentation_index > 10:
            trend = "stable"
        else:
            trend = "declining"

        return {
            "monitored_regions": num_regions,
            "fragmentation_index": fragmentation_index,
            "conflicting_policies": conflicting,
            "cohesion_score": cohesion,
            "fragmentation_trend": trend,
        }

    def to_schema(self, result: dict) -> GovernanceFragmentationDetection:
        return GovernanceFragmentationDetection(
            detection_id=f"{PREFIX}-GFD-{uuid.uuid4().hex[:8]}",
            monitored_regions=result["monitored_regions"],
            fragmentation_index=result["fragmentation_index"],
            conflicting_policies=result["conflicting_policies"],
            cohesion_score=result["cohesion_score"],
            fragmentation_trend=result["fragmentation_trend"],
        )
