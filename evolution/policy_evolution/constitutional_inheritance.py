from __future__ import annotations

"""ConstitutionalInheritanceTracker — tracks parent-child constitutional fidelity."""

import hashlib
from typing import Any

from evolution.policy_evolution.schemas import ConstitutionalInheritance


class ConstitutionalInheritanceTracker:
    """Tracks constitutional inheritance between parent and child constitutions.

    Verifies that the inheritance chain remains unbroken and computes
    fidelity scores based on detected violations.
    """

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Execute constitutional inheritance tracking.

        Parameters
        ----------
        data : dict | None
            Expected keys:
            - parent_constitution (str)
            - child_constitution (str)
            - inheritance_violations (list[str], optional)
            - expected_constraints (int, optional)
            - inheritance_id (str, optional)

        Returns
        -------
        dict[str, Any]
        """
        if data is None:
            data = {}

        parent_constitution: str = str(data.get("parent_constitution", ""))
        child_constitution: str = str(data.get("child_constitution", ""))
        inheritance_violations: list[str] = list(data.get("inheritance_violations", []))
        expected_constraints: int = int(data.get("expected_constraints", 1))

        # Auto-detect violations if none provided
        if not inheritance_violations and parent_constitution and child_constitution:
            inheritance_violations = self._detect_violations(
                parent_constitution, child_constitution
            )

        # Constitutional fidelity: 1.0 minus ratio of violations to expected constraints
        denominator = max(1, expected_constraints)
        violations_ratio = len(inheritance_violations) / denominator
        constitutional_fidelity = round(max(0.0, 1.0 - violations_ratio), 4)

        # SHA-256 hash of inheritance data
        hash_input = f"{parent_constitution}|{child_constitution}|{','.join(inheritance_violations)}"
        inheritance_hash = hashlib.sha256(hash_input.encode("utf-8")).hexdigest()

        result: dict[str, Any] = {
            "inheritance_id": data.get("inheritance_id", ""),
            "parent_constitution": parent_constitution,
            "child_constitution": child_constitution,
            "inheritance_violations": inheritance_violations,
            "constitutional_fidelity": constitutional_fidelity,
            "inheritance_hash": inheritance_hash,
        }
        return result

    @staticmethod
    def _detect_violations(parent: str, child: str) -> list[str]:
        """Detect violations by comparing parent and child constitutions."""
        violations: list[str] = []
        parent_words = set(parent.lower().split())
        child_words = set(child.lower().split())

        # Key terms expected to be preserved
        key_terms = {"shall", "must", "rights", "policy", "governance", "rule", "compliance"}
        for term in key_terms:
            if term in parent_words and term not in child_words:
                violations.append(f"Missing key term: {term}")

        # Check for significant content loss
        if child_words and parent_words:
            loss_ratio = len(parent_words - child_words) / max(1, len(parent_words))
            if loss_ratio > 0.5:
                violations.append(f"Significant content loss: {loss_ratio:.2f}")

        return violations

    def to_schema(self, result: dict[str, Any]) -> ConstitutionalInheritance:
        """Convert a result dict into a ConstitutionalInheritance model."""
        return ConstitutionalInheritance(
            inheritance_id=result.get("inheritance_id", ""),
            parent_constitution=result.get("parent_constitution", ""),
            child_constitution=result.get("child_constitution", ""),
            inheritance_violations=result.get("inheritance_violations", []),
            constitutional_fidelity=result.get("constitutional_fidelity", 0.0),
            inheritance_hash=result.get("inheritance_hash", ""),
        )
