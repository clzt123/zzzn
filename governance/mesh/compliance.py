"""governance/mesh/compliance — cross-region compliance auditing"""

from __future__ import annotations

import uuid
from datetime import datetime

from governance.mesh.schemas import CrossRegionComplianceAudit


class CrossRegionComplianceAuditor:
    """Audits compliance across multiple regions."""

    def __init__(self) -> None:
        self._audits: dict[str, CrossRegionComplianceAudit] = {}

    def audit(
        self,
        regions: list[str],
        policies: list[str],
    ) -> CrossRegionComplianceAudit:
        """Audit compliance across regions for given policies.

        Computes compliance_pct as: compliant_regions / total_regions * 100.
        A simple simulation: each region has 80% chance of being compliant.
        In a real system this would query actual compliance status per region.
        """
        audit_id = f"CA-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        non_compliant: list[str] = []
        findings: list[dict] = []

        for region in regions:
            # Simulate compliance check - in production this would query real status
            region_compliant = True
            for policy in policies:
                if not self._check_policy_compliance(region, policy):
                    region_compliant = False
                    findings.append({
                        "region": region,
                        "policy": policy,
                        "status": "non_compliant",
                        "detail": f"Policy {policy} validation failed in region {region}",
                    })
            if not region_compliant:
                non_compliant.append(region)

        compliance_pct = round(
            (len(regions) - len(non_compliant)) / max(len(regions), 1) * 100, 2
        )

        audit = CrossRegionComplianceAudit(
            audit_id=audit_id,
            audit_scope=policies,
            regions_audited=regions,
            compliance_pct=compliance_pct,
            non_compliant_regions=non_compliant,
            findings=findings,
            audit_date=datetime.utcnow(),
        )
        self._audits[audit_id] = audit
        return audit

    def non_compliant_summary(self, audit: CrossRegionComplianceAudit) -> dict:
        """Generate a summary dict of non-compliance."""
        return {
            "audit_id": audit.audit_id,
            "compliance_pct": audit.compliance_pct,
            "non_compliant_regions": audit.non_compliant_regions,
            "finding_count": len(audit.findings),
        }

    @staticmethod
    def _check_policy_compliance(region: str, policy: str) -> bool:
        """Simulated compliance check. Returns True for compliant."""
        # Deterministic simulation based on region+policy hash
        return (hash(region + policy) % 10) >= 2
