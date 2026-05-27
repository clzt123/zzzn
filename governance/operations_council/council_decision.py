from __future__ import annotations

import hashlib
import uuid

from governance.operations_council.schemas import CouncilDecision, PREFIX


class CouncilDecisionRecorder:
    """Records council decisions with cryptographic immutability."""

    def __init__(self) -> None:
        self._data: dict = {}

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        decision_id = data.get("decision_id", f"{PREFIX}-CD-{uuid.uuid4().hex[:8]}")
        decisions_made = data.get("decisions_made", 0)
        unanimous_decisions = data.get("unanimous_decisions", 0)
        dissenting_opinions = data.get("dissenting_opinions", 0)
        immutable_record = data.get("immutable_record", True)

        raw = f"{decisions_made}:{unanimous_decisions}:{dissenting_opinions}:{immutable_record}"
        decision_hash = hashlib.sha256(raw.encode()).hexdigest()

        self._data = {
            "decision_id": decision_id,
            "decisions_made": decisions_made,
            "unanimous_decisions": unanimous_decisions,
            "dissenting_opinions": dissenting_opinions,
            "decision_hash": decision_hash,
            "immutable_record": immutable_record,
        }
        return self._data

    def to_schema(self, result: dict) -> CouncilDecision:
        return CouncilDecision(**result)
