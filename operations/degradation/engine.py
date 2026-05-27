"""operations/degradation/engine — singleton degradation engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime
from typing import Literal

from operations.degradation.schemas import (
    DegradationAction,
    DegradationPolicy,
    DegradationReport,
    DegradationState,
)
from operations.degradation.policy import DegradationPolicyRegistry
from operations.degradation.state_machine import DegradationStateMachine
from operations.degradation.sse_degradation import SSEGracefulDegrader
from operations.degradation.orchestrator_partial import OrchestratorPartialDisabler
from operations.degradation.fallback_mode import FallbackOnlyActivator
from operations.degradation.low_cost_mode import LowCostModeActivator
from operations.degradation.tenant_priority import TenantPriorityRouter
from operations.degradation.emergency_mode import EmergencySafeModeActivator


class DegradationEngine:
    """Singleton engine orchestrating all degradation capabilities."""

    _instance: DegradationEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.policy_registry = DegradationPolicyRegistry()
        self.state_machine = DegradationStateMachine()
        self.sse_degrader = SSEGracefulDegrader()
        self.orchestrator_disabler = OrchestratorPartialDisabler()
        self.fallback_activator = FallbackOnlyActivator()
        self.low_cost_activator = LowCostModeActivator()
        self.tenant_router = TenantPriorityRouter()
        self.emergency_activator = EmergencySafeModeActivator()

    @classmethod
    def get_instance(cls) -> DegradationEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def evaluate(
        self,
        triggers: list[str] | None = None,
        policy: DegradationPolicy | None = None,
    ) -> DegradationReport:
        triggers = triggers or []
        if policy is None:
            policy = self.policy_registry.create()

        state = self.state_machine.create_initial()
        actions: list[DegradationAction] = []

        for trigger in triggers:
            t = trigger.lower()
            if "sse" in t and self.state_machine.can_transition(state, "degraded_sse"):
                sse_config = self.sse_degrader.configure()
                actions.append(self.sse_degrader.degrade(sse_config))
                state = self.state_machine.transition(state, "degraded_sse")
            elif "orchestrator" in t and self.state_machine.can_transition(state, "partial_orchestrator"):
                orch_config = self.orchestrator_disabler.configure(disable_components=["non_critical"])
                actions.append(self.orchestrator_disabler.disable(orch_config))
                state = self.state_machine.transition(state, "partial_orchestrator")
            elif "vendor" in t or "fallback" in t:
                if self.state_machine.can_transition(state, "fallback_only"):
                    fb_config = self.fallback_activator.configure()
                    actions.append(self.fallback_activator.activate(fb_config))
                    state = self.state_machine.transition(state, "fallback_only")
            elif "cost" in t or "budget" in t:
                if self.state_machine.can_transition(state, "low_cost"):
                    lc_config = self.low_cost_activator.configure()
                    actions.append(self.low_cost_activator.activate(lc_config))
                    state = self.state_machine.transition(state, "low_cost")
            elif "critical" in t or "emergency" in t:
                if self.state_machine.can_transition(state, "emergency_safe"):
                    em_config = self.emergency_activator.configure()
                    actions.append(self.emergency_activator.activate(em_config))
                    state = self.state_machine.transition(state, "emergency_safe")

        report_id = f"DEGRADE-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        overall: Literal["pending", "degraded", "restored", "emergency"]
        if state.current_state == "emergency_safe":
            overall = "emergency"
        elif state.current_state == "normal":
            overall = "restored" if actions else "pending"
        else:
            overall = "degraded"

        return DegradationReport(
            report_id=report_id,
            policy=policy,
            current_state=state,
            actions=actions,
            summary=f"Degradation evaluated: {len(triggers)} triggers, {len(actions)} actions, final state: {state.current_state}",
            overall_result=overall,
        )
