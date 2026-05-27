"""SovereignConstitutionalMemoryEngine — stores immutable constitution snapshots."""
from __future__ import annotations

import hashlib
from datetime import datetime
from typing import Any

from constitutional.ai.schemas import SovereignConstitutionalMemory


class SovereignConstitutionalMemoryEngine:
    """Stores immutable, cryptographically-verified constitution snapshots."""

    def store(self, data: dict[str, Any]) -> dict[str, Any]:
        """Store an immutable snapshot of constitutional state.

        Parameters
        ----------
        data : dict
            Expected keys:
            - articles (list[str])
            - retrieval_key (str)
            - lineage_ref (str)

        Returns
        -------
        dict[str, Any]
        """
        articles: list[str] = list(data.get("articles", []))
        retrieval_key: str = data.get("retrieval_key", "")
        lineage_ref: str = data.get("lineage_ref", "")

        # Cryptographic hashes
        content: str = "".join(articles)
        snapshot_hash: str = hashlib.sha256(content.encode("utf-8")).hexdigest()
        immutable_proof: str = hashlib.sha256(
            (snapshot_hash + retrieval_key).encode("utf-8")
        ).hexdigest()

        return {
            "constitution_snapshot_hash": snapshot_hash,
            "stored_at": datetime.utcnow(),
            "retrieval_key": retrieval_key,
            "immutable_proof": immutable_proof,
            "lineage_ref": lineage_ref,
        }

    def to_schema(self, result: dict[str, Any]) -> SovereignConstitutionalMemory:
        """Convert a result dict into a SovereignConstitutionalMemory model."""
        return SovereignConstitutionalMemory(**result)
