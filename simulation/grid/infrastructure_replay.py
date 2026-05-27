"""simulation/grid/infrastructure_replay — infrastructure change replay engine"""

from __future__ import annotations

import hashlib
import json
import uuid

from simulation.grid.schemas import InfrastructureReplay


class InfrastructureReplayer:
    """Replays infrastructure changes with deterministic content addressing."""

    def replay(self, data: dict | None = None, seed: int = 42) -> dict:
        data = data or {}

        resource_type = data.get("resource_type", "")
        change_type = data.get("change_type", "")
        recovery_time_ms = data.get("recovery_time_ms", 0.0)
        dependency_count = data.get("dependency_count", 0)
        manifest = data.get("manifest", "")

        change_hash = hashlib.sha256(
            json.dumps(data, sort_keys=True, default=str).encode()
        ).hexdigest()
        replay_hash = change_hash

        return {
            "replay_hash": replay_hash,
            "seed": seed,
            "immutable_manifest": manifest,
            "resource_type": resource_type,
            "change_type": change_type,
            "recovery_time_ms": recovery_time_ms,
            "dependency_count": dependency_count,
            "change_hash": change_hash,
            "rollback_safe": True,
        }

    def to_schema(self, result: dict) -> InfrastructureReplay:
        return InfrastructureReplay(
            id=uuid.uuid4(),
            replay_hash=result["replay_hash"],
            seed=result["seed"],
            immutable_manifest=result["immutable_manifest"],
            resource_type=result["resource_type"],
            change_type=result["change_type"],
            recovery_time_ms=result["recovery_time_ms"],
            dependency_count=result["dependency_count"],
            change_hash=result["change_hash"],
            rollback_safe=result["rollback_safe"],
        )
