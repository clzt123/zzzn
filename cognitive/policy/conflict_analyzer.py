"""cognitive/policy/conflict_analyzer — policy conflict detection and resolution"""

from __future__ import annotations

import uuid

from cognitive.policy.schemas import PolicyConflictAnalysis


class PolicyConflictAnalyzer:
    """Detects conflicts between policies and proposes resolution options."""

    def analyze(
        self,
        policies: list[dict] | None = None,
    ) -> list[dict]:
        policies = policies or []
        conflicts: list[dict] = []

        for i, p1 in enumerate(policies):
            for j, p2 in enumerate(policies):
                if i >= j:
                    continue

                conflict_type = self._detect_conflict_type(p1, p2)
                if conflict_type is not None:
                    severity = self._assess_severity(p1, p2, conflict_type)
                    conflicts.append({
                        "conflicting_policies": [p1.get("policy_id", ""), p2.get("policy_id", "")],
                        "conflict_type": conflict_type,
                        "severity": severity,
                        "resolution_options": self._propose_resolutions(p1, p2, conflict_type),
                        "impact_assessment": self._assess_impact(p1, p2, severity),
                    })

        return conflicts

    def _detect_conflict_type(self, p1: dict, p2: dict) -> str | None:
        domain1 = p1.get("domain", "")
        domain2 = p2.get("domain", "")
        rule1 = p1.get("rule", "")
        rule2 = p2.get("rule", "")

        # Direct conflict: same domain, contradictory rules
        if domain1 == domain2 and rule1 and rule2:
            keywords1 = set(rule1.lower().split())
            keywords2 = set(rule2.lower().split())
            opposing = {"must", "shall", "required"} & keywords1 and {"must_not", "prohibited", "cannot"} & keywords2
            if opposing or (keywords1 & {"must", "shall"} and keywords2 & {"must", "shall"} and rule1 != rule2):
                return "direct"

        # Transitive conflict: overlapping domains
        if domain1 and domain2 and domain1 != domain2:
            overlap = set(domain1.split(".")) & set(domain2.split("."))
            if overlap:
                return "transitive"

        # Temporal: different effective dates
        if p1.get("effective_date") and p2.get("effective_date"):
            if p1["effective_date"] != p2["effective_date"]:
                return "temporal"

        return None

    def _assess_severity(self, p1: dict, p2: dict, conflict_type: str) -> str:
        if conflict_type == "direct":
            if p1.get("priority") == "critical" or p2.get("priority") == "critical":
                return "critical"
            return "high"
        elif conflict_type == "transitive":
            return "medium"
        return "low"

    def _propose_resolutions(self, p1: dict, p2: dict, conflict_type: str) -> list[str]:
        resolutions = [
            f"Merge {p1.get('policy_id')} and {p2.get('policy_id')} into unified policy",
            f"Add precedence rule between {p1.get('policy_id')} and {p2.get('policy_id')}",
        ]
        if conflict_type == "direct":
            resolutions.append(f"Deprecate one policy and absorb into the other")
        elif conflict_type == "temporal":
            resolutions.append(f"Align effective dates and add transition period")
        return resolutions

    def _assess_impact(self, p1: dict, p2: dict, severity: str) -> str:
        impact_map = {
            "critical": f"Critical operational impact if {p1.get('policy_id')} and {p2.get('policy_id')} remain in conflict",
            "high": f"Significant compliance risk between conflicting policies",
            "medium": f"Moderate governance friction; resolution recommended",
            "low": f"Minor policy overlap; can be addressed in next review cycle",
        }
        return impact_map.get(severity, "Unknown impact")

    def to_schema(self, conflict: dict) -> PolicyConflictAnalysis:
        return PolicyConflictAnalysis(
            analysis_id=f"CP-CONF-{uuid.uuid4().hex[:8]}",
            conflicting_policies=conflict["conflicting_policies"],
            conflict_type=conflict["conflict_type"],
            severity=conflict["severity"],
            resolution_options=conflict["resolution_options"],
            impact_assessment=conflict["impact_assessment"],
        )
