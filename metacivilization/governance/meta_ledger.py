from __future__ import annotations

import hashlib
from datetime import datetime
from typing import Any

from metacivilization.governance.schemas import ImmutableMetaGovernanceLedger


class ImmutableMetaGovernanceLedgerEngine:
    """Maintains a hash-chained immutable meta-governance ledger.

    Each entry cryptographically references the previous entry via SHA-256,
    producing an append-only chain of governance events. The immutable_proof
    combines the previous hash with the current content hash, ensuring
    tamper-evident records.
    """

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data = data or {}
        self._chain: list[dict[str, Any]] = []

    def record(self) -> dict[str, Any]:
        entry_type = self._data.get("entry_type", "governance_event")
        content = self._data.get("meta_content", "")
        previous_hash = self._data.get("previous_meta_hash", "")
        if not previous_hash and self._chain:
            previous_hash = self._chain[-1].get("meta_content_hash", "")
        content_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()
        proof = hashlib.sha256(
            f"{previous_hash}{content_hash}{entry_type}{datetime.utcnow().isoformat()}".encode("utf-8")
        ).hexdigest()
        entry = {
            "entry_type": entry_type,
            "meta_content_hash": content_hash,
            "previous_meta_hash": previous_hash,
            "immutable_proof": proof,
        }
        self._chain.append(entry)
        return entry

    def to_schema(self, result: dict[str, Any]) -> ImmutableMetaGovernanceLedger:
        return ImmutableMetaGovernanceLedger(
            entry_type=result["entry_type"],
            meta_content_hash=result["meta_content_hash"],
            previous_meta_hash=result["previous_meta_hash"],
            immutable_proof=result["immutable_proof"],
        )
