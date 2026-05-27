"""operations/self_healing/retry — retry orchestration with backoff + jitter"""

from __future__ import annotations

import random
import uuid

from operations.self_healing.schemas import RecoveryAction, RetryOrchestration, RollbackStrategy


class RetryOrchestrator:
    """Orchestrates retry plans with exponential backoff and jitter."""

    def plan(
        self,
        target_service: str,
        max_retries: int = 3,
        base_delay_ms: int = 1000,
        max_delay_ms: int = 30000,
    ) -> RetryOrchestration:
        return RetryOrchestration(
            plan_id=f"retry-{uuid.uuid4().hex[:8]}",
            target_service=target_service,
            max_retries=max_retries,
            base_delay_ms=base_delay_ms,
            max_delay_ms=max_delay_ms,
            jitter=True,
            backoff_multiplier=2.0,
        )

    def next_delay(self, orchestration: RetryOrchestration) -> int:
        """Calculate the next retry delay with optional jitter."""
        delay = orchestration.base_delay_ms * (orchestration.backoff_multiplier ** orchestration.current_attempt)
        delay = min(delay, orchestration.max_delay_ms)
        if orchestration.jitter:
            delay = int(delay * (0.5 + random.random()))
        orchestration.current_attempt += 1
        return delay

    def to_action(
        self,
        orchestration: RetryOrchestration,
        order: int = 0,
        trace_id: str = "",
    ) -> RecoveryAction:
        strategy = RollbackStrategy(
            strategy_id=f"rollback-{uuid.uuid4().hex[:8]}",
            healing_action=f"retry {orchestration.target_service} up to {orchestration.max_retries} times",
            rollback_action=f"stop retrying {orchestration.target_service}, revert to original",
        )
        return RecoveryAction(
            action_id=orchestration.plan_id,
            action_type="retry",
            target=orchestration.target_service,
            parameters={
                "max_retries": orchestration.max_retries,
                "base_delay_ms": orchestration.base_delay_ms,
                "max_delay_ms": orchestration.max_delay_ms,
            },
            order=order,
            rollback_strategy=strategy,
            trace_id=trace_id,
        )
