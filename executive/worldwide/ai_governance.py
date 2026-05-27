"""executive/worldwide/ai_governance — analyzes global AI governance posture across regions"""

from __future__ import annotations

import uuid

from executive.worldwide.schemas import GlobalAIGovernancePosture


class GlobalAIGovernancePostureAnalyzer:
    """Analyzes AI governance posture aggregated across all regions."""

    def analyze(
        self,
        region_compliance: dict[str, float] | None = None,
        violations: int = 0,
        drifts: int = 0,
    ) -> GlobalAIGovernancePosture:
        region_compliance = region_compliance or {}

        regions_compliant = 0
        regions_non_compliant = 0

        for score in region_compliance.values():
            if score >= 80.0:
                regions_compliant += 1
            else:
                regions_non_compliant += 1

        total_regions = len(region_compliance)
        if total_regions > 0:
            overall_compliance_pct = sum(region_compliance.values()) / total_regions
        else:
            overall_compliance_pct = 100.0

        audit_coverage_pct = 100.0 if total_regions == 0 else min(100.0, (regions_compliant / total_regions) * 100)

        return GlobalAIGovernancePosture(
            posture_id=f"gov-posture-{uuid.uuid4().hex[:8]}",
            overall_compliance_pct=round(overall_compliance_pct, 2),
            regions_compliant=regions_compliant,
            regions_non_compliant=regions_non_compliant,
            critical_violations=violations,
            policy_drifts_detected=drifts,
            audit_coverage_pct=round(audit_coverage_pct, 2),
        )

    def needs_immediate_attention(self, posture: GlobalAIGovernancePosture) -> bool:
        return posture.critical_violations > 0 or posture.regions_non_compliant > 0
