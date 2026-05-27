"""governance/human_oversight/executive_override — executive override controller"""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime

from governance.human_oversight.schemas import ExecutiveOverrideMechanism

PREFIX = "GHO"


class ExecutiveOverrideController:
    """Controller for executive override mechanisms."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        available = data.get("overrides_available", 10)
        executed = data.get("overrides_executed", 2)
        emergencies = data.get("emergency_overrides", ["circuit_breaker_1", "emergency_stop"])
        approval_required = data.get("executive_approval_required", True)

        raw = f"{PREFIX}-EO-{available}-{executed}-{'-'.join(emergencies)}"
        audit_hash = hashlib.sha256(raw.encode()).hexdigest()

        override_id = f"{PREFIX}-EO-{uuid.uuid4().hex[:8]}"

        return {
            "override_id": override_id,
            "overrides_available": available,
            "overrides_executed": executed,
            "override_audit_hash": audit_hash,
            "emergency_overrides": emergencies,
            "executive_approval_required": approval_required,
        }

    def to_schema(self, result: dict) -> ExecutiveOverrideMechanism:
        return ExecutiveOverrideMechanism(
            override_id=result["override_id"],
            overrides_available=result["overrides_available"],
            overrides_executed=result["overrides_executed"],
            override_audit_hash=result["override_audit_hash"],
            emergency_overrides=result["emergency_overrides"],
            executive_approval_required=result["executive_approval_required"],
        )
