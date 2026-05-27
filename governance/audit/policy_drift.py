"""governance/audit/policy_drift — governance policy drift detection"""

from __future__ import annotations

from governance.audit.schemas import AuditSeverity, GovernancePolicyDrift


class PolicyDriftDetector:
    """Detects drift between configured governance policies and actual metrics."""

    def detect(
        self,
        policy_name: str,
        configured_value: str,
        actual_value: str,
        drift_threshold_pct: float = 10.0,
    ) -> GovernancePolicyDrift | None:
        try:
            configured_num = float(configured_value.replace("%", ""))
            actual_num = float(actual_value.replace("%", ""))
        except ValueError:
            # Non-numeric values: compare as strings
            if configured_value != actual_value:
                return GovernancePolicyDrift(
                    policy_name=policy_name,
                    configured_value=configured_value,
                    actual_value=actual_value,
                    drift_pct=100.0,
                    severity=AuditSeverity.HIGH,
                )
            return None

        if configured_num == 0:
            drift_pct = abs(actual_num) * 100.0 if actual_num != 0 else 0.0
        else:
            drift_pct = abs((actual_num - configured_num) / configured_num) * 100.0

        if drift_pct <= drift_threshold_pct:
            return None

        severity = AuditSeverity.HIGH if drift_pct > 50 else AuditSeverity.MEDIUM

        return GovernancePolicyDrift(
            policy_name=policy_name,
            configured_value=configured_value,
            actual_value=actual_value,
            drift_pct=round(drift_pct, 2),
            severity=severity,
        )

    def detect_all(
        self,
        policies: dict[str, tuple[str, str]],
        drift_threshold_pct: float = 10.0,
    ) -> list[GovernancePolicyDrift]:
        drifts: list[GovernancePolicyDrift] = []
        for policy_name, (configured, actual) in policies.items():
            result = self.detect(policy_name, configured, actual, drift_threshold_pct)
            if result:
                drifts.append(result)
        return drifts
