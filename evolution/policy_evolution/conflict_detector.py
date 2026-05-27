from __future__ import annotations

"""AutomaticConflictDetector — detects and resolves policy conflicts before deployment."""

import hashlib
from typing import Any

from evolution.policy_evolution.schemas import ConflictDetectionResult


class AutomaticConflictDetector:
    """Detects conflicts between two policies automatically.

    Analyzes policy pairs for semantic conflicts and generates
    resolution suggestions based on conflict type and severity.
    """

    CONFLICT_TYPES: dict[str, str] = {
        "contradiction": "Policies directly contradict each other in their requirements.",
        "overlap": "Policies overlap partially, creating ambiguous jurisdiction.",
        "precedence": "Policies have unclear precedence ordering.",
        "scope": "Policies have conflicting scopes of application.",
        "timing": "Policies have conflicting temporal constraints.",
    }

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Execute automatic conflict detection between two policies.

        Parameters
        ----------
        data : dict | None
            Expected keys:
            - policy_a (str)
            - policy_b (str)
            - conflict_type (str, optional)
            - conflict_severity (float, optional)
            - conflict_id (str, optional)

        Returns
        -------
        dict[str, Any]
        """
        if data is None:
            data = {}

        policy_a: str = str(data.get("policy_a", ""))
        policy_b: str = str(data.get("policy_b", ""))
        conflict_type: str = str(data.get("conflict_type", ""))
        conflict_severity: float = float(data.get("conflict_severity", 0.0))

        # Auto-detect conflict type if not provided
        if not conflict_type and policy_a and policy_b:
            conflict_type = self._detect_conflict_type(policy_a, policy_b)

        # Auto-compute severity if not provided
        if conflict_severity == 0.0 and policy_a and policy_b:
            conflict_severity = self._compute_severity(policy_a, policy_b)

        # Generate resolution suggestion
        resolution_suggestion = self._generate_resolution(conflict_type, conflict_severity)

        # SHA-256 hash
        hash_input = f"{policy_a}|{policy_b}|{conflict_type}|{conflict_severity:.4f}"
        conflict_hash = hashlib.sha256(hash_input.encode("utf-8")).hexdigest()

        result: dict[str, Any] = {
            "conflict_id": data.get("conflict_id", ""),
            "policy_a": policy_a,
            "policy_b": policy_b,
            "conflict_type": conflict_type or "unknown",
            "conflict_severity": round(conflict_severity, 4),
            "resolution_suggestion": resolution_suggestion,
            "conflict_hash": conflict_hash,
        }
        return result

    @staticmethod
    def _detect_conflict_type(policy_a: str, policy_b: str) -> str:
        """Auto-detect the type of conflict between two policies."""
        a_words = set(policy_a.lower().split())
        b_words = set(policy_b.lower().split())

        # Contradiction: opposite keywords
        contradicting_pairs = [("must", "must not"), ("shall", "shall not"),
                               ("required", "prohibited"), ("allow", "deny")]
        for pos, neg in contradicting_pairs:
            if (pos in a_words and neg in b_words) or (neg in a_words and pos in b_words):
                return "contradiction"

        # Overlap: significant shared terms
        intersection = a_words & b_words
        union = a_words | b_words
        if union and len(intersection) / len(union) > 0.3:
            return "overlap"

        # Default
        return "scope"

    @staticmethod
    def _compute_severity(policy_a: str, policy_b: str) -> float:
        """Compute conflict severity based on policy content divergence."""
        a_words = set(policy_a.lower().split())
        b_words = set(policy_b.lower().split())

        union = a_words | b_words
        if not union:
            return 0.0

        intersection = a_words & b_words
        divergence = 1.0 - (len(intersection) / len(union))
        return round(divergence, 4)

    def _generate_resolution(self, conflict_type: str, severity: float) -> str:
        """Generate a resolution suggestion based on conflict type and severity."""
        resolutions: dict[str, str] = {
            "contradiction": (
                "Resolve contradiction by establishing clear precedence: designate one policy "
                "as primary and the other as secondary with explicit override conditions."
            ),
            "overlap": (
                "Resolve overlap by defining clear boundaries: specify distinct applicability "
                "scopes for each policy to eliminate ambiguous jurisdiction."
            ),
            "precedence": (
                "Resolve precedence by ordering: assign explicit priority levels to each policy "
                "and document the resolution chain for all conflict scenarios."
            ),
            "scope": (
                "Resolve scope conflict by refining domains: narrow each policy's scope to "
                "non-overlapping domains with clear boundary definitions."
            ),
            "timing": (
                "Resolve timing conflict by sequencing: define temporal ordering constraints "
                "and explicit time-window applicability for each policy."
            ),
        }

        base = resolutions.get(conflict_type, "Review and reconcile the conflicting policies "
                               "by establishing clear precedence and scope boundaries.")

        if severity >= 0.7:
            base += " HIGH PRIORITY: Immediate resolution required before deployment."
        elif severity >= 0.4:
            base += " MEDIUM PRIORITY: Resolve before next release cycle."
        else:
            base += " LOW PRIORITY: Document and schedule for review."

        return base

    def to_schema(self, result: dict[str, Any]) -> ConflictDetectionResult:
        """Convert a result dict into a ConflictDetectionResult model."""
        return ConflictDetectionResult(
            conflict_id=result.get("conflict_id", ""),
            policy_a=result.get("policy_a", ""),
            policy_b=result.get("policy_b", ""),
            conflict_type=result.get("conflict_type", ""),
            conflict_severity=result.get("conflict_severity", 0.0),
            resolution_suggestion=result.get("resolution_suggestion", ""),
            conflict_hash=result.get("conflict_hash", ""),
        )
