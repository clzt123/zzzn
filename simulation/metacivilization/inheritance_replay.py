from __future__ import annotations

import hashlib
import uuid
from typing import Any

from simulation.metacivilization.schemas import PREFIX, CivilizationInheritanceReplay


class CivilizationInheritanceReplayEngine:
    """Deterministic civilization inheritance replay using SHA-256 chain hashing."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self.data: dict[str, Any] = data or {}

    def run(self) -> dict[str, Any]:
        lineages: list[str] = self.data.get(
            "lineages",
            [
                "ancient_foundation",
                "classical_legacy",
                "medieval_transformation",
                "renaissance_rebirth",
                "enlightenment_expansion",
                "modern_synthesis",
            ],
        )

        chain: list[str] = []
        for lineage in lineages:
            hasher = hashlib.sha256()
            if chain:
                hasher.update(chain[-1].encode("utf-8"))
            hasher.update(lineage.encode("utf-8"))
            chain.append(hasher.hexdigest())

        depth: int = len(lineages)
        accuracy: float = 1.0 if len(chain) == len(lineages) and len(chain) > 0 else 0.0
        lineage_preserved: bool = accuracy >= 1.0

        return {
            "replay_id": f"{PREFIX}-CIR-{uuid.uuid4().hex[:8]}",
            "inheritance_chain": chain,
            "inheritance_depth": depth,
            "replay_accuracy": accuracy,
            "lineage_preserved": lineage_preserved,
        }

    def to_schema(
        self, result: dict[str, Any]
    ) -> CivilizationInheritanceReplay:
        return CivilizationInheritanceReplay(
            replay_id=result["replay_id"],
            inheritance_chain=result["inheritance_chain"],
            inheritance_depth=result["inheritance_depth"],
            replay_accuracy=result["replay_accuracy"],
            lineage_preserved=result["lineage_preserved"],
        )
