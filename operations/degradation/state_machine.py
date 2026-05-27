"""operations/degradation/state_machine — reversible degradation transitions"""

from __future__ import annotations

import uuid
from datetime import datetime

from operations.degradation.schemas import DegradationState


class DegradationStateMachine:
    """Manages reversible degradation state transitions."""

    _VALID_TRANSITIONS: dict[str, list[str]] = {
        "normal": ["degraded_sse", "partial_orchestrator", "fallback_only", "low_cost", "emergency_safe"],
        "degraded_sse": ["normal", "partial_orchestrator", "emergency_safe"],
        "partial_orchestrator": ["normal", "degraded_sse", "fallback_only", "emergency_safe"],
        "fallback_only": ["normal", "low_cost", "emergency_safe"],
        "low_cost": ["normal", "fallback_only", "emergency_safe"],
        "emergency_safe": ["normal"],
    }

    def create_initial(self) -> DegradationState:
        return DegradationState(
            state_id=f"state-{uuid.uuid4().hex[:8]}",
            current_state="normal",
        )

    def can_transition(self, state: DegradationState, target: str) -> bool:
        allowed = self._VALID_TRANSITIONS.get(state.current_state, [])
        return target in allowed

    def transition(self, state: DegradationState, target: str) -> DegradationState:
        if not self.can_transition(state, target):
            raise ValueError(f"Cannot transition from {state.current_state} to {target}")

        new_state = DegradationState(
            state_id=f"state-{uuid.uuid4().hex[:8]}",
            current_state=target,
            previous_state=state.current_state,
            transitioned_at=datetime.utcnow(),
            revertible=target != "emergency_safe" or state.current_state == "emergency_safe",
        )
        return new_state

    def restore(self, state: DegradationState) -> DegradationState:
        if state.current_state == "normal":
            return state
        if state.previous_state == state.current_state:
            return self.transition(state, "normal")
        return self.transition(state, state.previous_state)
