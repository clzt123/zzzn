"""Constitutional Stability Mapper — builds stability heatmap from constitution states."""

from __future__ import annotations

from typing import Any

from executive.civilization_command.schemas import ConstitutionalStabilityMap


class ConstitutionalStabilityMapper:
    """Maps constitution states into a stability heatmap and score."""

    def map(self, data: dict[str, Any]) -> dict[str, Any]:
        """Map constitution stability data.

        Args:
            data: Dict with optional keys: map_id, tracked_constitutions,
                  stable_count, drifting_count, unstable_count, stability_heatmap.

        Returns:
            Dict with computed stability metrics.
        """
        map_id = data.get("map_id", "CSM-0001")
        tracked_constitutions = int(data.get("tracked_constitutions", 0))
        stable_count = int(data.get("stable_count", 0))
        drifting_count = int(data.get("drifting_count", 0))
        unstable_count = int(data.get("unstable_count", 0))
        stability_heatmap = dict(data.get("stability_heatmap", {}))

        if tracked_constitutions == 0:
            tracked_constitutions = stable_count + drifting_count + unstable_count

        if tracked_constitutions > 0:
            overall_stability_score = round(
                (stable_count * 1.0 + drifting_count * 0.5 + unstable_count * 0.0)
                / tracked_constitutions
                * 100.0,
                2,
            )
        else:
            overall_stability_score = 0.0

        return {
            "map_id": map_id,
            "tracked_constitutions": tracked_constitutions,
            "stable_count": stable_count,
            "drifting_count": drifting_count,
            "unstable_count": unstable_count,
            "stability_heatmap": stability_heatmap,
            "overall_stability_score": overall_stability_score,
        }

    def to_schema(self, data: dict[str, Any]) -> ConstitutionalStabilityMap:
        """Convert map result dict to a ConstitutionalStabilityMap schema."""
        result = self.map(data)
        return ConstitutionalStabilityMap(**result)
