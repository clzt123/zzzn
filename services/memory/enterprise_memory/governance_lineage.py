"""memory/enterprise_memory/governance_lineage — governance lineage tracker"""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime

from .schemas import GovernanceLineageRecord, PREFIX


class GovernanceLineageTracker:
    """Tracks immutable and auditable governance lineage records."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}

        policy_name = str(data.get("policy_name", data.get("policy", "")))
        policy_versions = list(data.get("policy_versions", data.get("versions", [])))
        decision_timeline = list(data.get("decision_timeline", data.get("timeline", [])))
        governance_fidelity = float(data.get("governance_fidelity", data.get("fidelity", 1.0)))

        # Clamp to [0, 1]
        governance_fidelity = max(0.0, min(1.0, governance_fidelity))

        # SHA-256 hash of content
        content = (
            f"{policy_name}:{'|'.join(sorted(policy_versions))}:"
            f"{'|'.join(decision_timeline)}:"
            f"{governance_fidelity:.4f}"
        )
        lineage_hash = hashlib.sha256(content.encode()).hexdigest()

        record_id = str(
            data.get(
                "record_id",
                f"{PREFIX}-GL-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}",
            )
        )

        return {
            "record_id": record_id,
            "policy_name": policy_name,
            "policy_versions": policy_versions,
            "decision_timeline": decision_timeline,
            "governance_fidelity": round(governance_fidelity, 4),
            "lineage_hash": lineage_hash,
        }

    def to_schema(self, result: dict) -> GovernanceLineageRecord:
        return GovernanceLineageRecord(
            record_id=str(result.get("record_id", "")),
            policy_name=str(result.get("policy_name", "")),
            policy_versions=list(result.get("policy_versions", [])),
            decision_timeline=list(result.get("decision_timeline", [])),
            governance_fidelity=round(float(result.get("governance_fidelity", 1.0)), 4),
            lineage_hash=str(result.get("lineage_hash", "")),
        )
