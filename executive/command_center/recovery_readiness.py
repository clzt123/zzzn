"""executive/command_center/recovery_readiness — composite readiness calculator"""

from __future__ import annotations

import uuid

from executive.command_center.schemas import RecoveryReadinessScore


class RecoveryReadinessCalculator:
    """Calculates composite recovery readiness scores."""

    def calculate(
        self,
        backup_health: float = 0.0,
        rollback_readiness: float = 0.0,
        failover_tested: bool = False,
    ) -> RecoveryReadinessScore:
        readiness_id = f"readiness-{uuid.uuid4().hex[:8]}"

        # Weighted composite
        overall = backup_health * 0.3 + rollback_readiness * 0.4 + (30.0 if failover_tested else 0.0)
        overall = min(100.0, max(0.0, overall))

        if overall >= 90:
            grade = "A"
        elif overall >= 75:
            grade = "B"
        elif overall >= 50:
            grade = "C"
        elif overall >= 30:
            grade = "D"
        else:
            grade = "F"

        return RecoveryReadinessScore(
            readiness_id=readiness_id,
            overall_score=round(overall, 2),
            backup_health=round(backup_health, 2),
            rollback_readiness=round(rollback_readiness, 2),
            failover_tested=failover_tested,
            grade=grade,
        )
