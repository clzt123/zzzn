"""cognitive/policy/governance_impact — governance change impact analysis"""

from __future__ import annotations

import uuid

from cognitive.policy.schemas import GovernanceImpactAnalysis


class GovernanceImpactAnalyzer:
    """Analyzes the impact of governance changes across domains and stakeholders."""

    def analyze(
        self,
        policy_change: str = "",
        current_state: dict | None = None,
        proposed_state: dict | None = None,
    ) -> dict:
        current_state = current_state or {}
        proposed_state = proposed_state or {}

        affected_domains: list[str] = []
        risk_increase = 0.0
        compliance_shift = 0.0
        stakeholder_impact: dict[str, str] = {}

        # Compare current vs proposed
        all_keys = set(current_state.keys()) | set(proposed_state.keys())

        for key in all_keys:
            current_val = current_state.get(key, 0)
            proposed_val = proposed_state.get(key, 0)

            if isinstance(current_val, (int, float)) and isinstance(proposed_val, (int, float)):
                delta = proposed_val - current_val
                if abs(delta) > 0.01:
                    affected_domains.append(key)
                    if delta > 0:
                        risk_increase += delta * 0.3
                        compliance_shift += delta * 0.5
                        stakeholder_impact[key] = f"Increase of {delta:.1f} — review required"
                    else:
                        compliance_shift += delta * 0.5
                        stakeholder_impact[key] = f"Decrease of {abs(delta):.1f} — positive improvement"

        risk_increase = min(100.0, max(0.0, risk_increase))
        compliance_shift = max(-100.0, min(100.0, compliance_shift))

        return {
            "policy_change": policy_change,
            "affected_domains": affected_domains,
            "risk_increase_pct": round(risk_increase, 2),
            "compliance_shift": round(compliance_shift, 2),
            "stakeholder_impact": stakeholder_impact,
        }

    def to_schema(self, result: dict) -> GovernanceImpactAnalysis:
        return GovernanceImpactAnalysis(
            analysis_id=f"CP-GOV-{uuid.uuid4().hex[:8]}",
            policy_change=result["policy_change"],
            affected_domains=result["affected_domains"],
            risk_increase_pct=result["risk_increase_pct"],
            compliance_shift=result["compliance_shift"],
            stakeholder_impact=result["stakeholder_impact"],
        )
