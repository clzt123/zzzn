"""operations/reliability/rollback_readiness — rollback readiness assessment"""

from __future__ import annotations

from operations.reliability.schemas import RollbackReadiness


class RollbackReadinessAssessor:
    """Assesses rollback readiness based on baselines, backups, and snapshots."""

    def assess(
        self,
        has_active_baseline: bool,
        has_backup: bool,
        last_successful_rollback_days: int,
        snapshot_count: int = 0,
    ) -> RollbackReadiness:
        score = 100.0

        # No active baseline: -40 points
        if not has_active_baseline:
            score -= 40.0
        # No backup: -30 points
        if not has_backup:
            score -= 30.0
        # Last rollback > 90 days ago: penalty proportional to staleness
        if last_successful_rollback_days > 90:
            staleness_days = last_successful_rollback_days - 90
            score -= min(20.0, staleness_days / 30.0 * 5.0)
        # No snapshots: -10 points
        if snapshot_count == 0:
            score -= 10.0

        return RollbackReadiness(
            readiness_score=round(max(0.0, score), 2),
            has_active_baseline=has_active_baseline,
            has_backup=has_backup,
            last_successful_rollback_days=last_successful_rollback_days,
            snapshot_count=snapshot_count,
        )
