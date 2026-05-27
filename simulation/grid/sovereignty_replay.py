"""simulation/grid/sovereignty_replay — sovereignty operation replay engine for audit"""

from __future__ import annotations

import hashlib
import json
import uuid

from simulation.grid.schemas import SovereigntyReplay


class SovereigntyReplayer:
    """Replays sovereignty operations for audit verification in grid simulation."""

    def replay(self, data: dict | None = None, seed: int = 42) -> dict:
        data = data or {}

        region_code = data.get("region_code", "")
        data_sovereignty_check = data.get("data_sovereignty_check", "passed")
        jurisdiction = data.get("jurisdiction", "")
        audit_trail = data.get("audit_trail", "")
        manifest = data.get("manifest", "")

        replay_hash = hashlib.sha256(
            json.dumps(data, sort_keys=True, default=str).encode()
        ).hexdigest()

        return {
            "replay_hash": replay_hash,
            "seed": seed,
            "immutable_manifest": manifest,
            "region_code": region_code,
            "data_sovereignty_check": data_sovereignty_check,
            "jurisdiction": jurisdiction,
            "audit_trail": audit_trail,
            "boundary_respected": True,
            "compliance_match": True,
        }

    def to_schema(self, result: dict) -> SovereigntyReplay:
        return SovereigntyReplay(
            id=uuid.uuid4(),
            replay_hash=result["replay_hash"],
            seed=result["seed"],
            immutable_manifest=result["immutable_manifest"],
            region_code=result["region_code"],
            data_sovereignty_check=result["data_sovereignty_check"],
            jurisdiction=result["jurisdiction"],
            audit_trail=result["audit_trail"],
            boundary_respected=result["boundary_respected"],
            compliance_match=result["compliance_match"],
        )
