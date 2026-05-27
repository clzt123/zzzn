from __future__ import annotations

import hashlib
from typing import Any

from constitutional.metagovernance.schemas import SovereignConstitutionalLineage


class SovereignConstitutionalLineageEngine:
    """Engine for building sovereign constitutional lineage using SHA-256 chains.

    Constructs a cryptographically verifiable lineage chain where each descendant
    link is a SHA-256 hash of the prior link concatenated with the descendant
    identifier, producing a tamper-evident lineage proof.
    """

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self.data = data if data is not None else {}

    def assess(self) -> dict[str, Any]:
        root: str = self.data.get("root", "sovereign_root_constitution")
        descendants: list[str] = self.data.get("descendants", [])

        root_hash = hashlib.sha256(root.encode("utf-8")).hexdigest()
        lineage_chain: list[str] = [root_hash]

        chain_hash = root_hash
        for descendant in descendants:
            chain_input = f"{chain_hash}:{descendant}".encode("utf-8")
            chain_hash = hashlib.sha256(chain_input).hexdigest()
            lineage_chain.append(chain_hash)

        lineage_depth = len(lineage_chain)
        lineage_integrity = max(0.5, 1.0 - (0.02 * (lineage_depth - 1)))

        return {
            "root_constitution": root,
            "lineage_chain": lineage_chain,
            "lineage_depth": lineage_depth,
            "lineage_integrity": round(lineage_integrity, 4),
        }

    def to_schema(
        self, result: dict[str, Any]
    ) -> SovereignConstitutionalLineage:
        return SovereignConstitutionalLineage(**result)
