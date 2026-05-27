"""executive/worldwide/stability_map — maps federation stability across regions"""

from __future__ import annotations

import uuid

from executive.worldwide.schemas import FederationStabilityMap


class FederationStabilityMapper:
    """Maps cross-region stability and identifies critical dependency paths."""

    def map_stability(
        self,
        region_stabilities: dict[str, float] | None = None,
        dependencies: dict[str, list[str]] | None = None,
    ) -> FederationStabilityMap:
        region_stabilities = region_stabilities or {}
        dependencies = dependencies or {}

        # Identify unstable regions (score < 60)
        unstable_regions = [
            region for region, score in region_stabilities.items()
            if score < 60.0
        ]

        # Compute weighted stability score
        if region_stabilities:
            stability_score = sum(region_stabilities.values()) / len(region_stabilities)
        else:
            stability_score = 100.0

        # Identify critical paths through dependency graph
        critical_paths = self._compute_critical_paths(dependencies, unstable_regions)

        return FederationStabilityMap(
            map_id=f"stability-map-{uuid.uuid4().hex[:8]}",
            stability_score=round(stability_score, 2),
            region_stabilities=region_stabilities,
            unstable_regions=unstable_regions,
            cross_region_dependencies=dependencies,
            critical_paths=critical_paths,
        )

    def _compute_critical_paths(
        self,
        dependencies: dict[str, list[str]],
        unstable_regions: list[str],
    ) -> list[list[str]]:
        """Find paths that pass through unstable regions."""
        critical_paths: list[list[str]] = []
        unstable_set = set(unstable_regions)

        for source, targets in dependencies.items():
            for target in targets:
                path = [source, target]
                if source in unstable_set or target in unstable_set:
                    critical_paths.append(path)

        return critical_paths

    def is_region_stable(self, stability_map: FederationStabilityMap, region: str) -> bool:
        score = stability_map.region_stabilities.get(region, 100.0)
        return score >= 60.0
