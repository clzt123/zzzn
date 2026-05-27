from __future__ import annotations

import hashlib
from typing import Any

from metacivilization.governance.schemas import ContinuityPreservingGovernanceInheritance


class ContinuityPreservingGovernanceInheritanceEngine:
    """Preserves governance continuity across generations of civilization.

    Computes inheritance lineage using SHA-256 hashing of parent governance
    identity and inherited rules, ensuring cryptographically traceable
    governance ancestry.
    """

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data = data or {}

    def inherit(self) -> dict[str, Any]:
        parent = self._data.get("parent_governance", "")
        rules = self._data.get("inherited_rules", [])
        generation = self._data.get("inheritance_generation", 1)
        preservation = self._data.get(
            "continuity_preservation_pct",
            self._compute_preservation(parent, rules, int(generation)),
        )
        lineage_hash = self._compute_lineage_hash(parent, rules, int(generation))
        return {
            "parent_governance": parent,
            "inherited_rules": rules,
            "inheritance_generation": int(generation),
            "continuity_preservation_pct": float(preservation),
            "lineage_hash": lineage_hash,
        }

    def _compute_preservation(self, parent: str, rules: list[str], generation: int) -> float:
        if not parent or not rules or generation < 1:
            return 0.0
        rule_factor = min(1.0, len(rules) * 0.1)
        gen_decay = 1.0 / float(generation)
        return min(100.0, (rule_factor * gen_decay) * 100.0)

    def _compute_lineage_hash(self, parent: str, rules: list[str], generation: int) -> str:
        content = f"{parent}||{generation}||" + "|".join(sorted(rules))
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    def to_schema(self, result: dict[str, Any]) -> ContinuityPreservingGovernanceInheritance:
        return ContinuityPreservingGovernanceInheritance(
            parent_governance=result["parent_governance"],
            inherited_rules=result["inherited_rules"],
            inheritance_generation=result["inheritance_generation"],
            continuity_preservation_pct=result["continuity_preservation_pct"],
        )
