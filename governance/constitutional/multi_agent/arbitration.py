"""ConflictArbitrationEngine — resolves constitutional conflicts between agents through structured arbitration."""
from __future__ import annotations

import hashlib
from typing import Any

from governance.constitutional.multi_agent.schemas import ConflictArbitrationRecord


class ConflictArbitrationEngine:
    """Arbitration resolver for multi-agent conflicts using constitutional rules."""

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Run arbitration analysis on the provided data.

        Parameters
        ----------
        data : dict | None
            Expected keys: arbitration_id, conflicting_agents, conflict_type,
            arbitration_rule_applied, resolution_accepted, appeal_count,
            arbitration_confidence, precedent_cited, arbitration_hash

        Returns
        -------
        dict[str, Any]
        """
        if data is None:
            return {
                "arbitration_id": "",
                "conflicting_agents": [],
                "conflict_type": "",
                "arbitration_rule_applied": "",
                "resolution_accepted": False,
                "appeal_count": 0,
                "arbitration_confidence": 0.0,
                "precedent_cited": [],
                "arbitration_hash": "",
            }

        conflicting_agents: list[str] = list(data.get("conflicting_agents", []))
        conflict_type: str = str(data.get("conflict_type", ""))
        arbitration_rule_applied: str = str(data.get("arbitration_rule_applied", ""))
        resolution_accepted: bool = bool(data.get("resolution_accepted", False))
        appeal_count: int = int(data.get("appeal_count", 0))
        arbitration_confidence: float = round(max(0.0, min(1.0, float(data.get("arbitration_confidence", 0.0)))), 4)
        precedent_cited: list[str] = list(data.get("precedent_cited", []))

        # Auto-accept resolution if confidence is high enough
        if not resolution_accepted and arbitration_confidence >= 0.9:
            resolution_accepted = True

        # Generate deterministic hash from data content
        content = (
            ",".join(sorted(conflicting_agents))
            + conflict_type
            + arbitration_rule_applied
            + str(resolution_accepted)
            + str(appeal_count)
            + str(arbitration_confidence)
            + ",".join(sorted(precedent_cited))
        )
        arbitration_hash: str = hashlib.sha256(content.encode("utf-8")).hexdigest()

        return {
            "arbitration_id": data.get("arbitration_id", ""),
            "conflicting_agents": conflicting_agents,
            "conflict_type": conflict_type,
            "arbitration_rule_applied": arbitration_rule_applied,
            "resolution_accepted": resolution_accepted,
            "appeal_count": appeal_count,
            "arbitration_confidence": arbitration_confidence,
            "precedent_cited": precedent_cited,
            "arbitration_hash": arbitration_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> ConflictArbitrationRecord:
        """Convert a result dict into a ConflictArbitrationRecord model."""
        return ConflictArbitrationRecord(**result)
