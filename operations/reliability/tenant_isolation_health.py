"""operations/reliability/tenant_isolation_health — tenant isolation health scoring"""

from __future__ import annotations

from operations.reliability.schemas import TenantIsolationHealth


class TenantIsolationHealthScorer:
    """Scores tenant isolation health based on cross-tenant access attempts."""

    def score(
        self,
        total_tenants: int,
        cross_tenant_access_attempts: int,
        incidents: list[str] | None = None,
    ) -> TenantIsolationHealth:
        if total_tenants == 0:
            return TenantIsolationHealth(
                health_score=100.0,
                total_tenants=0,
                cross_tenant_access_attempts=0,
            )

        # Each cross-tenant access attempt costs 10 points, max 100 penalty
        penalty = min(100.0, cross_tenant_access_attempts * 10.0)
        # Each incident costs 5 points extra
        incident_penalty = min(50.0, len(incidents or []) * 5.0)
        health_score = max(0.0, 100.0 - penalty - incident_penalty)

        return TenantIsolationHealth(
            health_score=round(health_score, 2),
            total_tenants=total_tenants,
            cross_tenant_access_attempts=cross_tenant_access_attempts,
            incidents=incidents or [],
        )
