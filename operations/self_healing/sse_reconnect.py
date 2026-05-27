"""operations/self_healing/sse_reconnect — deterministic SSE reconnect orchestration"""

from __future__ import annotations

import uuid

from operations.self_healing.schemas import RecoveryAction, RollbackStrategy, SSEReconnectPlan


class SSEReconnectOrchestrator:
    """Orchestrates deterministic SSE reconnection plans."""

    def plan(
        self,
        connection_id: str,
        max_reconnect_attempts: int = 5,
        reconnect_backoff_ms: int = 1000,
    ) -> SSEReconnectPlan:
        steps: list[dict] = []
        for i in range(max_reconnect_attempts):
            delay = reconnect_backoff_ms * (2 ** i)
            steps.append({
                "attempt": i + 1,
                "delay_ms": delay,
                "action": "reconnect" if i < max_reconnect_attempts - 1 else "escalate",
            })

        return SSEReconnectPlan(
            plan_id=f"sse-reconnect-{uuid.uuid4().hex[:8]}",
            connection_id=connection_id,
            max_reconnect_attempts=max_reconnect_attempts,
            reconnect_backoff_ms=reconnect_backoff_ms,
            steps=steps,
            deterministic=True,
        )

    def to_action(
        self,
        plan: SSEReconnectPlan,
        order: int = 0,
        trace_id: str = "",
    ) -> RecoveryAction:
        strategy = RollbackStrategy(
            strategy_id=f"rollback-{uuid.uuid4().hex[:8]}",
            healing_action=f"SSE reconnect for connection {plan.connection_id}",
            rollback_action=f"close SSE connection {plan.connection_id}, revert to polling",
        )
        return RecoveryAction(
            action_id=plan.plan_id,
            action_type="sse_reconnect",
            target=plan.connection_id,
            parameters={
                "max_reconnect_attempts": plan.max_reconnect_attempts,
                "reconnect_backoff_ms": plan.reconnect_backoff_ms,
                "steps": len(plan.steps),
            },
            order=order,
            rollback_strategy=strategy,
            trace_id=trace_id,
        )
