"""operations/incident_command/blast_radius — dependency-graph impact estimation"""

from __future__ import annotations

import uuid

from operations.incident_command.schemas import BlastRadiusEstimate


class BlastRadiusEstimator:
    """Estimates blast radius using dependency graph analysis."""

    def estimate(
        self,
        incident_id: str,
        affected_services: list[str] | None = None,
        affected_tenants: list[str] | None = None,
        dependency_chain: list[str] | None = None,
    ) -> BlastRadiusEstimate:
        affected_services = affected_services or []
        affected_tenants = affected_tenants or []
        dependency_chain = dependency_chain or []

        # Simple model: each affected service contributes to impact percentage
        impact = min(100.0, len(affected_services) * 15.0 + len(affected_tenants) * 10.0)

        return BlastRadiusEstimate(
            estimate_id=f"blast-{uuid.uuid4().hex[:8]}",
            incident_id=incident_id,
            affected_services=affected_services,
            affected_tenants=affected_tenants,
            estimated_impact_pct=round(impact, 2),
            dependency_chain=dependency_chain,
        )

    def severity_from_impact(self, impact_pct: float) -> str:
        if impact_pct >= 80:
            return "sev1"
        elif impact_pct >= 60:
            return "sev2"
        elif impact_pct >= 40:
            return "sev3"
        elif impact_pct >= 20:
            return "sev4"
        return "sev5"
