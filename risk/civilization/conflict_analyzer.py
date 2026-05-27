"""risk/civilization/conflict_analyzer — sovereign conflict probability estimation"""

from __future__ import annotations

import uuid

from risk.civilization.schemas import SovereignConflictProbability

PREFIX = "RCV"


class SovereignConflictAnalyzer:
    """Estimates inter-region conflict probability from disputed issues."""

    def analyze(self, data: dict | None = None) -> dict:
        data = data or {}

        region_a = data.get("region_a", "")
        region_b = data.get("region_b", "")
        issues = data.get("disputed_issues", [])
        tension = data.get("tension_index", 0.0)
        diplomacy = data.get("diplomacy_score", 100.0)

        if isinstance(issues, list):
            issue_list = [str(i) for i in issues if i]
        else:
            issue_list = []

        # Conflict probability from tension and number of issues
        issue_weight = min(40.0, len(issue_list) * 10.0)
        tension_weight = min(60.0, float(tension))
        conflict_prob = min(100.0, round(issue_weight + tension_weight, 2))

        # Mediation possible if diplomacy score is still reasonable
        mediation = float(diplomacy) > 30.0

        # Escalation risk
        if conflict_prob > 70:
            escalation = "critical"
        elif conflict_prob > 40:
            escalation = "high"
        elif conflict_prob > 15:
            escalation = "moderate"
        else:
            escalation = "low"

        return {
            "region_pair": [str(region_a), str(region_b)] if region_a or region_b else [],
            "conflict_probability": conflict_prob,
            "disputed_issues": issue_list,
            "mediation_possible": mediation,
            "escalation_risk": escalation,
        }

    def to_schema(self, result: dict) -> SovereignConflictProbability:
        return SovereignConflictProbability(
            conflict_id=f"{PREFIX}-SCP-{uuid.uuid4().hex[:8]}",
            region_pair=result["region_pair"],
            conflict_probability=result["conflict_probability"],
            disputed_issues=result["disputed_issues"],
            mediation_possible=result["mediation_possible"],
            escalation_risk=result["escalation_risk"],
        )
