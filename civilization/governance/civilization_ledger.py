"""CivilizationLedgerEngine — records immutable ledger entries with hash chain."""
from __future__ import annotations

import hashlib
import uuid
from datetime import datetime

from civilization.governance.schemas import PREFIX, CivilizationLedgerRecord


class CivilizationLedgerEngine:
    """Engine for recording immutable, hash-chained ledger entries."""

    def __init__(self):
        self._previous_hash: str = "0" * 64  # Genesis hash

    def record(self, data: dict) -> dict:
        """Record a new immutable ledger entry.

        Args:
            data: dict with optional keys: entry_type, content

        Returns:
            dict with ledger record
        """
        entry_type = data.get("entry_type", "governance_event")
        content = data.get("content", f"Ledger entry at {datetime.utcnow().isoformat()}")

        content_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()
        signature_payload = f"{content_hash}|{self._previous_hash}|{datetime.utcnow().isoformat()}"
        signature = hashlib.sha256(signature_payload.encode("utf-8")).hexdigest()
        immutable_proof = hashlib.sha256(f"{signature}|{content_hash}".encode("utf-8")).hexdigest()

        ledger_id = f"{PREFIX}-LEDGER-{uuid.uuid4().hex[:8]}"
        previous_hash = self._previous_hash

        # Update the chain
        self._previous_hash = signature

        return {
            "ledger_id": ledger_id,
            "entry_type": entry_type,
            "content_hash": content_hash,
            "previous_hash": previous_hash,
            "signature": signature,
            "immutable_proof": immutable_proof,
        }

    def to_schema(self, result: dict) -> CivilizationLedgerRecord:
        """Convert ledger record dictionary to a CivilizationLedgerRecord schema object."""
        return CivilizationLedgerRecord(
            ledger_id=result.get("ledger_id", f"{PREFIX}-LEDGER-{uuid.uuid4().hex[:8]}"),
            entry_type=result.get("entry_type", ""),
            content_hash=result.get("content_hash", ""),
            previous_hash=result.get("previous_hash", ""),
            signature=result.get("signature", ""),
            immutable_proof=result.get("immutable_proof", ""),
        )
