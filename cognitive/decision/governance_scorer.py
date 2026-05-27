"""cognitive/decision/governance_scorer — governance-aware decision scoring"""

from __future__ import annotations

import uuid

from cognitive.decision.schemas import CognitiveDecision, PolicyConstraint


class GovernanceAwareScorer:
    """Scores decision candidates against governance policies, applying constraint penalties."""

    def score(
        self,
        decision_candidate: dict | None = None,
        governance_rules: list[dict] | None = None,
    ) -> dict:
        decision_candidate = decision_candidate or {}
        governance_rules = governance_rules or []

        base_score = decision_candidate.get("base_score", 50.0)
        violations: list[dict] = []
        penalty_total = 0.0

        for rule in governance_rules:
            field = rule.get("field", "")
            rule_type = rule.get("type", "soft")
            threshold = rule.get("threshold", 0)
            penalty = rule.get("penalty", 10)

            actual_value = decision_candidate.get(field)
            if actual_value is None:
                continue

            if actual_value < threshold:
                effective_penalty = penalty if rule_type == "hard" else penalty * 0.5
                penalty_total += effective_penalty
                violations.append({
                    "rule_id": rule.get("rule_id", "unknown"),
                    "field": field,
                    "expected_min": threshold,
                    "actual": actual_value,
                    "penalty_applied": effective_penalty,
                    "type": rule_type,
                })

        governance_score = max(0.0, min(100.0, base_score - penalty_total))

        return {
            "candidate_id": decision_candidate.get("candidate_id", "unknown"),
            "base_score": base_score,
            "governance_score": round(governance_score, 2),
            "penalty_total": round(penalty_total, 2),
            "violations": violations,
            "rules_evaluated": len(governance_rules),
            "violation_count": len(violations),
            "compliant": len(violations) == 0,
        }

    def to_constraints(self, rules: list[dict] | None = None) -> list[PolicyConstraint]:
        rules = rules or []
        constraints: list[PolicyConstraint] = []
        for rule in rules:
            constraints.append(PolicyConstraint(
                constraint_id=f"PC-{uuid.uuid4().hex[:8]}",
                policy_ref=rule.get("rule_id", "unknown"),
                constraint_type=rule.get("type", "soft"),
                applies_to_decision_type="general",
                rule=f"Field '{rule.get('field', '')}' >= {rule.get('threshold', 0)}",
                penalty_for_violation=str(rule.get("penalty", 10)),
            ))
        return constraints

    def to_decision(self, result: dict) -> CognitiveDecision:
        decision_id = f"CD-DEC-{uuid.uuid4().hex[:8]}"
        return CognitiveDecision(
            decision_id=decision_id,
            decision_type="governance",
            decision_label=f"Governance score: {result.get('governance_score', 0):.1f}",
            inputs_summary=f"Evaluated {result.get('rules_evaluated', 0)} rules, {result.get('violation_count', 0)} violations",
            selected_option="Compliant" if result.get("compliant") else "Non-compliant",
            confidence=result.get("governance_score", 50.0),
            rationale=f"Base={result.get('base_score')}, Penalty={result.get('penalty_total')}",
            lineage_ref=f"{decision_id}-lineage",
            policy_constraints_applied=[v.get("rule_id", "") for v in result.get("violations", [])],
        )
