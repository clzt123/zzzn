"""risk/global_cognitive/governance_collapse — AI governance collapse risk detection"""

from __future__ import annotations

import uuid

from risk.global_cognitive.schemas import AIGovernanceCollapseDetection


class AIGovernanceCollapseDetector:
    """Detects AI governance collapse risks across frameworks."""

    def detect(self, data: dict | None = None) -> dict:
        data = data or {}

        frameworks = data.get("frameworks", {})
        oversight_quality = data.get("oversight_quality_pct", 80.0)
        audit_coverage = data.get("audit_coverage_pct", 70.0)
        enforcement_strength = data.get("enforcement_strength_pct", 75.0)

        triggers: list[str] = []
        at_risk: list[str] = []

        stability = (oversight_quality * 0.35 + audit_coverage * 0.30 + enforcement_strength * 0.35)

        if oversight_quality < 40:
            triggers.append("Weak oversight regime")
        if audit_coverage < 30:
            triggers.append("Insufficient audit coverage")
        if enforcement_strength < 40:
            triggers.append("Weak enforcement mechanisms")

        for name, health in frameworks.items():
            if health < 50:
                at_risk.append(name)
                triggers.append(f"Framework {name} at risk: {health}%")

        ttc = stability / max(len(at_risk), 1) if at_risk else stability * 3.0

        safeguards = [
            "Strengthen oversight committee independence",
            "Mandate regular third-party audits",
            "Implement automated enforcement pipelines",
            "Establish cross-jurisdictional governance treaties",
        ]

        return {
            "governance_stability_score": round(stability, 2),
            "collapse_triggers": triggers,
            "at_risk_frameworks": at_risk,
            "time_to_collapse_days": round(ttc, 1),
            "recommended_safeguards": safeguards,
        }

    def to_schema(self, result: dict) -> AIGovernanceCollapseDetection:
        return AIGovernanceCollapseDetection(
            detection_id=f"RGC-AIGC-{uuid.uuid4().hex[:8]}",
            governance_stability_score=result["governance_stability_score"],
            collapse_triggers=result["collapse_triggers"],
            at_risk_frameworks=result["at_risk_frameworks"],
            time_to_collapse_days=result["time_to_collapse_days"],
            recommended_safeguards=result["recommended_safeguards"],
        )
