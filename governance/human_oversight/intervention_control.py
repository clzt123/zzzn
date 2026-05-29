"""governance/human_oversight/intervention_control — operator intervention controller"""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime

from governance.human_oversight.schemas import OperatorInterventionControl

PREFIX = "GHO"


class OperatorInterventionController:
    """Controller for operator intervention mechanisms."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        triggered = data.get("interventions_triggered", 5)
        accepted = data.get("interventions_accepted", 4)
        total = max(triggered, 1)
        rate = min(accepted / total, 1.0)
        overrides = data.get("override_decisions", ["override_granted", "override_denied"])

        raw = f"{PREFIX}-OI-{triggered}-{accepted}-{datetime.utcnow().isoformat()}"
        lineage_hash = hashlib.sha256(raw.encode()).hexdigest()

        intervention_id = f"{PREFIX}-OI-{uuid.uuid4().hex[:8]}"

        return {
            "intervention_id": intervention_id,
            "interventions_triggered": triggered,
            "intervention_acceptance_rate": rate,
            "override_decisions": overrides,
            "intervention_lineage_hash": lineage_hash,
        }

    def to_schema(self, result: dict) -> OperatorInterventionControl:
        return OperatorInterventionControl(
            intervention_id=result["intervention_id"],
            interventions_triggered=result["interventions_triggered"],
            intervention_acceptance_rate=result["intervention_acceptance_rate"],
            override_decisions=result["override_decisions"],
            intervention_lineage_hash=result["intervention_lineage_hash"],
        )
