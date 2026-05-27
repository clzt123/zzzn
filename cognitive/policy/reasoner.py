"""cognitive/policy/reasoner — policy reasoning with evidence-based conclusions"""

from __future__ import annotations

import hashlib
import uuid

from cognitive.policy.schemas import PolicyReasoning


class PolicyReasoner:
    """Reasons about policies, producing evidence-based conclusions with digital signatures."""

    def reason(
        self,
        policy: dict | None = None,
        context: dict | None = None,
    ) -> dict:
        policy = policy or {}
        context = context or {}

        policy_id = policy.get("policy_id", "unknown")
        policy_text = policy.get("text", "")
        constraints = policy.get("constraints", [])

        evidence: list[str] = []
        confidence = 50.0
        conclusion_parts: list[str] = []

        # Evaluate policy constraints
        satisfied = 0
        total_constraints = len(constraints)
        for constraint in constraints:
            field = constraint.get("field", "")
            expected = constraint.get("expected")
            actual = context.get(field)

            if actual is not None and expected is not None:
                if isinstance(expected, (int, float)) and isinstance(actual, (int, float)):
                    if actual >= expected:
                        satisfied += 1
                        evidence.append(f"Constraint '{field}' satisfied: {actual} >= {expected}")
                    else:
                        evidence.append(f"Constraint '{field}' violated: {actual} < {expected}")
                elif actual == expected:
                    satisfied += 1
                    evidence.append(f"Constraint '{field}' matched: {actual} == {expected}")
                else:
                    evidence.append(f"Constraint '{field}' mismatch: {actual} != {expected}")

        if total_constraints > 0:
            confidence = (satisfied / total_constraints) * 100.0

        if confidence >= 80:
            conclusion_parts.append(f"Policy '{policy_id}' is compliant")
        elif confidence >= 50:
            conclusion_parts.append(f"Policy '{policy_id}' has partial compliance")
        else:
            conclusion_parts.append(f"Policy '{policy_id}' is non-compliant")

        conclusion = ". ".join(conclusion_parts)

        # Generate signature
        sig_input = f"{policy_id}:{conclusion}:{confidence:.1f}".encode()
        signature = hashlib.sha256(sig_input).hexdigest()[:32]

        return {
            "policy_ref": policy_id,
            "reasoning_type": "compliance",
            "conclusion": conclusion,
            "confidence": round(confidence, 2),
            "evidence": evidence,
            "signature": signature,
        }

    def to_schema(self, result: dict) -> PolicyReasoning:
        reasoning_id = f"CP-REAS-{uuid.uuid4().hex[:8]}"
        return PolicyReasoning(
            reasoning_id=reasoning_id,
            policy_ref=result["policy_ref"],
            reasoning_type=result.get("reasoning_type", "compliance"),
            conclusion=result["conclusion"],
            confidence=result["confidence"],
            evidence=result["evidence"],
            signature=result["signature"],
        )
