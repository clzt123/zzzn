"""governance/mesh/conflict — governance conflict detection and resolution"""

from __future__ import annotations

import uuid
from datetime import datetime

from governance.mesh.schemas import GovernanceConflict


class GovernanceConflictResolver:
    """Detects and resolves governance conflicts across regions."""

    def __init__(self) -> None:
        self._conflicts: dict[str, GovernanceConflict] = {}

    def detect_conflict(
        self,
        policy_id: str,
        regions: list[str],
        policy_versions: dict[str, int],
    ) -> GovernanceConflict | None:
        """Detect if there is a conflict for a policy across regions.

        Returns None if no conflict is found.
        """
        if len(regions) < 2:
            return None

        versions = [policy_versions.get(r, 0) for r in regions]
        if len(set(versions)) <= 1:
            return None  # No version divergence

        min_ver = min(versions)
        max_ver = max(versions)

        if max_ver - min_ver >= 3:
            severity = "critical"
        elif max_ver - min_ver >= 2:
            severity = "high"
        else:
            severity = "medium"

        conflict = GovernanceConflict(
            conflict_id=f"GC-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}",
            policy_id=policy_id,
            conflict_type="version_mismatch",
            regions_involved=list(regions),
            description=f"Version mismatch for {policy_id}: versions={policy_versions}",
            severity=severity,
            resolution_status="open",
        )
        self._conflicts[conflict.conflict_id] = conflict
        return conflict

    def resolve(
        self,
        conflict_id: str,
        resolution_notes: str = "",
    ) -> GovernanceConflict:
        """Mark a conflict as resolved."""
        conflict = self._conflicts.get(conflict_id)
        if conflict is None:
            conflict = GovernanceConflict(
                conflict_id=conflict_id,
                policy_id="unknown",
                description=resolution_notes or "Resolved externally",
                resolution_status="resolved",
            )
            self._conflicts[conflict_id] = conflict
        else:
            conflict.resolution_status = "resolved"
            if resolution_notes:
                conflict.description += f" | Resolution: {resolution_notes}"
        return conflict

    def list_active(self) -> list[GovernanceConflict]:
        """List all conflicts that are not resolved."""
        return [
            c for c in self._conflicts.values()
            if c.resolution_status != "resolved"
        ]

    def get_conflict(self, conflict_id: str) -> GovernanceConflict | None:
        return self._conflicts.get(conflict_id)
