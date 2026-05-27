"""continuum/governance/continuity_ledger.py — Hash-chained immutable continuity ledger engine."""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any

from continuum.governance.schemas import ImmutableContinuityLedger, PREFIX


class ImmutableContinuityLedgerEngine:
    """Hash-chained immutable ledger for recording continuity events.

    Each entry is cryptographically chained to the previous entry via SHA-256,
    producing an immutable proof of the entire continuity chain.
    """

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data: dict[str, Any] = data or {}
        self._result: dict[str, Any] = {}
        self._chain: list[dict[str, Any]] = []

    def process(self) -> dict[str, Any]:
        """Process continuity ledger data and return results."""
        entries_raw: list[dict[str, Any]] = self._data.get("ledger_entries", [])
        if not entries_raw:
            entries_raw = [{"entry_type": "genesis", "content": "continuum_origin"}]

        previous_hash: str = hashlib.sha256(b"continuum_root").hexdigest()
        ledger_records: list[dict[str, Any]] = []

        for entry in entries_raw:
            entry_type: str = entry.get("entry_type", "event")
            content: str = entry.get("content", "")

            continuity_hash_input: str = f"{previous_hash}|{entry_type}|{content}|{datetime.utcnow().isoformat()}"
            continuity_hash: str = hashlib.sha256(
                continuity_hash_input.encode("utf-8")
            ).hexdigest()

            immutable_proof: str = hashlib.sha256(
                f"{continuity_hash}|{previous_hash}|{str(uuid.uuid4())}".encode("utf-8")
            ).hexdigest()

            ledger_records.append(
                {
                    "entry_type": entry_type,
                    "continuity_hash": continuity_hash,
                    "previous_hash": previous_hash,
                    "immutable_proof": immutable_proof,
                    "recorded_at": datetime.utcnow(),
                }
            )
            previous_hash = continuity_hash

        chain_hash: str = hashlib.sha256(
            "|".join(r["continuity_hash"] for r in ledger_records).encode("utf-8")
        ).hexdigest() if ledger_records else previous_hash

        self._chain = ledger_records
        self._result = {
            "ledger_records": ledger_records,
            "chain_hash": chain_hash,
            "entry_count": len(ledger_records),
            "processed_at": datetime.utcnow(),
        }
        return self._result

    def to_schema(
        self, result: dict[str, Any] | None = None
    ) -> list[ImmutableContinuityLedger]:
        """Convert processing results to a list of ImmutableContinuityLedger schema instances."""
        r: dict[str, Any] = result if result is not None else self._result
        records: list[dict[str, Any]] = r.get("ledger_records", [])
        return [
            ImmutableContinuityLedger(
                entry_type=rec.get("entry_type", ""),
                continuity_hash=rec.get("continuity_hash", ""),
                previous_hash=rec.get("previous_hash", ""),
                immutable_proof=rec.get("immutable_proof", ""),
            )
            for rec in records
        ]
