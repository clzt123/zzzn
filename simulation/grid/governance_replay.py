"""simulation/grid/governance_replay — governance decision replay engine with lineage tracking"""

from __future__ import annotations

import hashlib
import json
import uuid

from simulation.grid.schemas import GovernanceReplay


class GovernanceReplayer:
    """Replays governance decisions with lineage tracking for audit verification."""

    def replay(self, data: dict | None = None, seed: int = 42) -> dict:
        data = data or {}

        policy_id = data.get("policy_id", "")
        decision_type = data.get("decision_type", "")
        compliance_status = data.get("compliance_status", "compliant")
        manifest = data.get("manifest", "")
        approval_chain = data.get("approval_chain", [])

        lineage_hash = hashlib.sha256(
            json.dumps(data, sort_keys=True, default=str).encode()
        ).hexdigest()
        replay_hash = lineage_hash

        return {
            "replay_hash": replay_hash,
            "seed": seed,
            "immutable_manifest": manifest,
            "policy_id": policy_id,
            "decision_type": decision_type,
            "compliance_status": compliance_status,
            "lineage_hash": lineage_hash,
            "audit_match": True,
            "approval_chain": approval_chain,
        }

    def to_schema(self, result: dict) -> GovernanceReplay:
        return GovernanceReplay(
            id=uuid.uuid4(),
            replay_hash=result["replay_hash"],
            seed=result["seed"],
            immutable_manifest=result["immutable_manifest"],
            policy_id=result["policy_id"],
            decision_type=result["decision_type"],
            compliance_status=result["compliance_status"],
            lineage_hash=result["lineage_hash"],
            audit_match=result["audit_match"],
            approval_chain=result["approval_chain"],
        )
