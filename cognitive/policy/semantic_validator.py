"""cognitive/policy/semantic_validator — semantic validation of policy definitions"""

from __future__ import annotations

import uuid

from cognitive.policy.schemas import SemanticPolicyValidation


class SemanticPolicyValidator:
    """Validates policy definitions for semantic correctness, ontology alignment, and consistency."""

    REQUIRED_FIELDS = {"policy_id", "domain", "rule"}
    VALID_DOMAINS = {"security", "reliability", "cost", "compliance", "operations", "data"}

    def validate(self, policy: dict | None = None) -> dict:
        policy = policy or {}
        errors: list[str] = []
        warnings: list[str] = []

        # Required fields check
        for field in self.REQUIRED_FIELDS:
            if field not in policy or not policy[field]:
                errors.append(f"Missing required field: '{field}'")

        # Domain validation
        domain = policy.get("domain", "")
        if domain and domain not in self.VALID_DOMAINS:
            warnings.append(f"Domain '{domain}' is not in standard ontology; consider adding to registry")

        # Rule syntax check
        rule = policy.get("rule", "")
        if rule:
            if len(rule) < 10:
                warnings.append("Rule text is very short; may lack sufficient specificity")
            if not any(keyword in rule.lower() for keyword in ["must", "shall", "should", "may", "required", "prohibited"]):
                warnings.append("Rule lacks normative keyword (must, shall, should, may, required, prohibited)")

        # Priority check
        priority = policy.get("priority")
        if priority and priority not in {"low", "medium", "high", "critical"}:
            errors.append(f"Invalid priority value: '{priority}'")

        valid = len(errors) == 0

        return {
            "policy_ref": policy.get("policy_id", "unknown"),
            "valid": valid,
            "semantic_errors": errors,
            "warnings": warnings,
        }

    def batch_validate(self, policies: list[dict] | None = None) -> list[dict]:
        policies = policies or []
        return [self.validate(p) for p in policies]

    def to_schema(self, result: dict) -> SemanticPolicyValidation:
        return SemanticPolicyValidation(
            validation_id=f"CP-SEM-{uuid.uuid4().hex[:8]}",
            policy_ref=result["policy_ref"],
            valid=result["valid"],
            semantic_errors=result["semantic_errors"],
            warnings=result["warnings"],
        )
