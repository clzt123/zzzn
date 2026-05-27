from __future__ import annotations

"""FormalGuardrailEnforcer — enforces formal safety boundaries on policy operations."""

import hashlib
from typing import Any

from evolution.policy_evolution.schemas import FormalGuardrail


class FormalGuardrailEnforcer:
    """Enforces formal guardrails to constrain policy evolution within safe boundaries.

    Validates guardrail rules, detects violations, and computes satisfaction scores
    with configurable enforcement levels.
    """

    VALID_ENFORCEMENT_LEVELS: set[str] = {"warning", "blocking", "advisory", "strict"}

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Execute formal guardrail enforcement.

        Parameters
        ----------
        data : dict | None
            Expected keys:
            - guardrail_rules (list[str])
            - violations_detected (int, optional)
            - enforcement_level (str, optional)
            - policies_to_check (list[str], optional)
            - guardrail_id (str, optional)

        Returns
        -------
        dict[str, Any]
        """
        if data is None:
            data = {}

        guardrail_rules: list[str] = list(data.get("guardrail_rules", []))
        violations_detected: int = int(data.get("violations_detected", 0))
        enforcement_level: str = str(data.get("enforcement_level", "warning"))
        policies_to_check: list[str] = list(data.get("policies_to_check", []))

        # Normalize enforcement level
        if enforcement_level not in self.VALID_ENFORCEMENT_LEVELS:
            enforcement_level = "warning"

        # Auto-detect violations if not provided
        if violations_detected == 0 and policies_to_check and guardrail_rules:
            violations_detected = self._detect_violations(guardrail_rules, policies_to_check)

        # Compute guardrail satisfaction
        total_checks = len(guardrail_rules) * max(1, len(policies_to_check))
        if total_checks == 0:
            total_checks = max(1, len(guardrail_rules))

        guardrail_satisfaction = round(
            max(0.0, 1.0 - violations_detected / max(1, total_checks)), 4
        )

        # SHA-256 hash
        rules_text = "|".join(sorted(guardrail_rules))
        policies_text = "|".join(policies_to_check)
        hash_input = f"{rules_text}|{policies_text}|{violations_detected}|{enforcement_level}"
        guardrail_hash = hashlib.sha256(hash_input.encode("utf-8")).hexdigest()

        result: dict[str, Any] = {
            "guardrail_id": data.get("guardrail_id", ""),
            "guardrail_rules": guardrail_rules,
            "violations_detected": violations_detected,
            "guardrail_satisfaction": guardrail_satisfaction,
            "enforcement_level": enforcement_level,
            "guardrail_hash": guardrail_hash,
        }
        return result

    @staticmethod
    def _detect_violations(rules: list[str], policies: list[str]) -> int:
        """Detect violations by checking policies against guardrail rules."""
        violations = 0
        for rule in rules:
            rule_keywords = set(rule.lower().split())
            if not rule_keywords:
                continue
            for policy in policies:
                policy_keywords = set(policy.lower().split())
                if not policy_keywords:
                    continue
                # A violation occurs when policy lacks key terms from the rule
                missing = rule_keywords - policy_keywords
                violation_ratio = len(missing) / len(rule_keywords)
                if violation_ratio > 0.5:
                    violations += 1
        return violations

    def to_schema(self, result: dict[str, Any]) -> FormalGuardrail:
        """Convert a result dict into a FormalGuardrail model."""
        return FormalGuardrail(
            guardrail_id=result.get("guardrail_id", ""),
            guardrail_rules=result.get("guardrail_rules", []),
            violations_detected=result.get("violations_detected", 0),
            guardrail_satisfaction=result.get("guardrail_satisfaction", 0.0),
            enforcement_level=result.get("enforcement_level", "warning"),
            guardrail_hash=result.get("guardrail_hash", ""),
        )
