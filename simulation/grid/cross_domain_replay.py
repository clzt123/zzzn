"""simulation/grid/cross_domain_replay — cross-domain replay engine connecting multiple domains"""

from __future__ import annotations

import hashlib
import json
import uuid

from simulation.grid.schemas import CrossDomainReplay


class CrossDomainReplayer:
    """Replays cross-domain scenarios connecting multiple domains in grid simulation."""

    def replay(self, data: dict | None = None, seed: int = 42) -> dict:
        data = data or {}

        source_domain = data.get("source_domain", "")
        target_domain = data.get("target_domain", "")
        integration_points = data.get("integration_points", 0)
        coupling_score = data.get("coupling_score", 0.0)
        manifest = data.get("manifest", "")

        bridge_hash = hashlib.sha256(
            json.dumps(data, sort_keys=True, default=str).encode()
        ).hexdigest()
        replay_hash = bridge_hash

        return {
            "replay_hash": replay_hash,
            "seed": seed,
            "immutable_manifest": manifest,
            "source_domain": source_domain,
            "target_domain": target_domain,
            "integration_points": integration_points,
            "coupling_score": coupling_score,
            "bridge_hash": bridge_hash,
            "domain_match": True,
        }

    def to_schema(self, result: dict) -> CrossDomainReplay:
        return CrossDomainReplay(
            id=uuid.uuid4(),
            replay_hash=result["replay_hash"],
            seed=result["seed"],
            immutable_manifest=result["immutable_manifest"],
            source_domain=result["source_domain"],
            target_domain=result["target_domain"],
            integration_points=result["integration_points"],
            coupling_score=result["coupling_score"],
            bridge_hash=result["bridge_hash"],
            domain_match=result["domain_match"],
        )
