"""operations/self_healing/engine — singleton self-healing engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

from operations.self_healing.schemas import (
    HealingPlan,
    HealingTimelineStep,
    RecoveryAction,
    SelfHealingReport,
)
from operations.self_healing.retry import RetryOrchestrator
from operations.self_healing.circuit import CircuitRecoveryManager
from operations.self_healing.degraded_mode import DegradedModeActivator
from operations.self_healing.vendor_fallback import VendorFallbackSwitcher
from operations.self_healing.sse_reconnect import SSEReconnectOrchestrator
from operations.self_healing.queue_mitigation import QueueMitigationPlanner
from operations.self_healing.runbook import RunbookRecommender
from operations.self_healing.confidence import ConfidenceScorer


class SelfHealingEngine:
    """Singleton engine that orchestrates all self-healing capabilities."""

    _instance: SelfHealingEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.retry = RetryOrchestrator()
        self.circuit = CircuitRecoveryManager()
        self.degraded_mode = DegradedModeActivator()
        self.vendor_fallback = VendorFallbackSwitcher()
        self.sse_reconnect = SSEReconnectOrchestrator()
        self.queue_mitigation = QueueMitigationPlanner()
        self.runbook = RunbookRecommender()
        self.confidence = ConfidenceScorer()

    @classmethod
    def get_instance(cls) -> SelfHealingEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def diagnose_and_heal(
        self,
        incident_id: str,
        symptoms: list[str],
        context: dict | None = None,
    ) -> SelfHealingReport:
        actions: list[RecoveryAction] = []
        trace_id = f"trace-{uuid.uuid4().hex[:12]}"

        for symptom in symptoms:
            s = symptom.lower()
            if "timeout" in s or "retry" in s:
                orch = self.retry.plan("llm_service", max_retries=3)
                actions.append(self.retry.to_action(orch, order=len(actions), trace_id=trace_id))
            if "circuit" in s or "breaker" in s:
                cfg = self.circuit.configure("vendor_api")
                self.circuit.trip(cfg)
                actions.append(self.circuit.to_action(cfg, order=len(actions), trace_id=trace_id))
            if "sse" in s or "disconnect" in s:
                plan = self.sse_reconnect.plan("conn-001")
                actions.append(self.sse_reconnect.to_action(plan, order=len(actions), trace_id=trace_id))
            if "queue" in s or "congestion" in s:
                depth = context.get("queue_depth", 500) if context else 500
                mit = self.queue_mitigation.plan("main-queue", current_depth=depth)
                actions.append(self.queue_mitigation.to_action(mit, order=len(actions), trace_id=trace_id))
            if "vendor" in s or "failover" in s:
                switch = self.vendor_fallback.switch("anthropic", symptom, trace_id)
                actions.append(self.vendor_fallback.to_action(switch, order=len(actions)))
            if "degraded" in s or "degradation" in s:
                actions.append(self.degraded_mode.activate(symptom, ["orchestrator", "api"]))

        # Always try runbook recommendation
        for symptom in symptoms:
            rec = self.runbook.recommend(symptom)
            if rec.confidence > 0.3:
                actions.append(self.runbook.to_action(rec, order=len(actions), trace_id=trace_id))

        confidence = self.confidence.score(healing_id=f"healing-{incident_id}")

        plan_id = f"healing-plan-{uuid.uuid4().hex[:8]}"
        healing_plan = HealingPlan(
            plan_id=plan_id,
            incident_id=incident_id,
            actions=actions,
            confidence=confidence,
            overall_rollback_strategy="Roll back all actions in reverse order",
        )

        # Build timeline from actions
        timeline: list[HealingTimelineStep] = []
        for action in actions:
            timeline.append(
                HealingTimelineStep(
                    step_id=f"step-{uuid.uuid4().hex[:8]}",
                    action=action,
                    status="pending",
                )
            )
        healing_plan.timeline = timeline

        report_id = f"HEAL-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return SelfHealingReport(
            report_id=report_id,
            healing_plan=healing_plan,
            actions_executed=len(actions),
            overall_result="pending",
        )
