"""operations/incident_command/state_machine — detect→mitigate→resolve→verify transitions"""

from __future__ import annotations

import uuid
from datetime import datetime

from operations.incident_command.schemas import IncidentState


class IncidentStateMachine:
    """Manages incident lifecycle state transitions."""

    _VALID_TRANSITIONS: dict[str, list[str]] = {
        "detected": ["triaging", "resolved"],
        "triaging": ["mitigating", "resolved"],
        "mitigating": ["resolving", "triaging"],
        "resolving": ["resolved", "mitigating"],
        "resolved": ["verified"],
        "verified": ["closed"],
        "closed": [],
    }

    def create(self, incident_id: str, severity: str = "sev3") -> IncidentState:
        return IncidentState(incident_id=incident_id, severity=severity)

    def can_transition(self, state: IncidentState, target: str) -> bool:
        return target in self._VALID_TRANSITIONS.get(state.state, [])

    def transition(self, state: IncidentState, target: str) -> IncidentState:
        if not self.can_transition(state, target):
            raise ValueError(f"Cannot transition from {state.state} to {target}")
        state.state = target
        state.updated_at = datetime.utcnow()
        return state

    def is_terminal(self, state: IncidentState) -> bool:
        return state.state == "closed"
