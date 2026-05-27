"""operations/self_healing/runbook — symptom-to-runbook recommendation"""

from __future__ import annotations

import uuid

from operations.self_healing.schemas import RecoveryAction, RollbackStrategy, RunbookRecommendation


class RunbookRecommender:
    """Matches symptoms to known runbooks for automated recommendations."""

    _RUNBOOKS: dict[str, tuple[str, str]] = {
        "sse_disconnect": ("SSE Reconnection Runbook", "production/runbooks/sse-reconnect.md"),
        "llm_timeout": ("LLM Timeout Recovery Runbook", "production/runbooks/llm-timeout.md"),
        "queue_congestion": ("Queue Congestion Runbook", "production/runbooks/queue-congestion.md"),
        "vendor_error": ("Vendor Failover Runbook", "production/runbooks/vendor-failover.md"),
        "high_latency": ("High Latency Runbook", "production/runbooks/high-latency.md"),
        "circuit_open": ("Circuit Breaker Recovery Runbook", "production/runbooks/circuit-breaker.md"),
    }

    def recommend(self, symptom: str) -> RunbookRecommendation:
        symptom_key = symptom.lower().replace(" ", "_").replace("-", "_")
        match: tuple[str, str] | None = None
        confidence = 0.0
        match_reason = ""

        for key, (name, path) in self._RUNBOOKS.items():
            if key == symptom_key:
                match = (name, path)
                confidence = 1.0
                match_reason = f"exact match on symptom '{symptom}'"
                break
            elif key in symptom_key or symptom_key in key:
                match = (name, path)
                confidence = 0.6
                match_reason = f"partial match: '{symptom}' ~ '{key}'"
                break

        if match is None:
            return RunbookRecommendation(
                recommendation_id=f"runbook-{uuid.uuid4().hex[:8]}",
                symptom=symptom,
                runbook_name="Generic Recovery Runbook",
                runbook_path="production/runbooks/generic-recovery.md",
                confidence=0.3,
                match_reason=f"no specific match for '{symptom}', falling back to generic",
            )

        return RunbookRecommendation(
            recommendation_id=f"runbook-{uuid.uuid4().hex[:8]}",
            symptom=symptom,
            runbook_name=match[0],
            runbook_path=match[1],
            confidence=confidence,
            match_reason=match_reason,
        )

    def to_action(
        self,
        recommendation: RunbookRecommendation,
        order: int = 0,
        trace_id: str = "",
    ) -> RecoveryAction:
        strategy = RollbackStrategy(
            strategy_id=f"rollback-{uuid.uuid4().hex[:8]}",
            healing_action=f"execute runbook: {recommendation.runbook_name}",
            rollback_action=f"revert runbook actions for {recommendation.runbook_name}",
        )
        return RecoveryAction(
            action_id=recommendation.recommendation_id,
            action_type="runbook",
            target=recommendation.runbook_path or recommendation.runbook_name,
            parameters={"symptom": recommendation.symptom, "confidence": recommendation.confidence},
            order=order,
            rollback_strategy=strategy,
            trace_id=trace_id,
        )
