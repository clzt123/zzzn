from __future__ import annotations

import hashlib
import uuid

from governance.operations_council.schemas import ConstitutionalOverride, PREFIX


class ConstitutionalOverrideTracker:
    """Tracks constitutional overrides and executive sign-off status."""

    def __init__(self) -> None:
        self._data: dict = {}

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        override_id = data.get("override_id", f"{PREFIX}-CO-{uuid.uuid4().hex[:8]}")
        overrides_requested = data.get("overrides_requested", 0)
        overrides_granted = data.get("overrides_granted", 0)
        override_rationale = data.get("override_rationale", [])
        executive_signoff = data.get("executive_signoff", False)

        raw = f"{override_id}:{overrides_requested}:{overrides_granted}:{executive_signoff}"
        override_hash = hashlib.sha256(raw.encode()).hexdigest()

        self._data = {
            "override_id": override_id,
            "overrides_requested": overrides_requested,
            "overrides_granted": overrides_granted,
            "override_rationale": list(override_rationale),
            "override_hash": override_hash,
            "executive_signoff": executive_signoff,
        }
        return self._data

    def to_schema(self, result: dict) -> ConstitutionalOverride:
        return ConstitutionalOverride(**result)
