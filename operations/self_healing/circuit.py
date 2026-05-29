"""operations/self_healing/circuit — circuit breaker triage + recovery"""

from __future__ import annotations

import uuid
from datetime import datetime

from operations.self_healing.schemas import CircuitBreakerConfig, RecoveryAction, RollbackStrategy


class CircuitRecoveryManager:
    """Manages circuit breaker triage and recovery for protected services."""

    def configure(
        self,
        service_name: str,
        failure_threshold: int = 5,
        recovery_timeout_ms: int = 30000,
    ) -> CircuitBreakerConfig:
        return CircuitBreakerConfig(
            service_name=service_name,
            failure_threshold=failure_threshold,
            recovery_timeout_ms=recovery_timeout_ms,
        )

    def trip(self, config: CircuitBreakerConfig) -> CircuitBreakerConfig:
        """Mark circuit as open after threshold reached."""
        config.failure_count += 1
        if config.failure_count >= config.failure_threshold:
            config.state = "open"
            config.last_failure_time = datetime.utcnow()
        return config

    def attempt_recovery(self, config: CircuitBreakerConfig) -> CircuitBreakerConfig:
        """Move circuit to half-open state for recovery attempt."""
        if config.state == "open":
            config.state = "half_open"
        return config

    def close(self, config: CircuitBreakerConfig) -> CircuitBreakerConfig:
        """Close circuit after successful recovery."""
        config.state = "closed"
        config.failure_count = 0
        return config

    def to_action(
        self,
        config: CircuitBreakerConfig,
        order: int = 0,
        trace_id: str = "",
    ) -> RecoveryAction:
        strategy = RollbackStrategy(
            strategy_id=f"rollback-{uuid.uuid4().hex[:8]}",
            healing_action=f"recover circuit for {config.service_name} (half_open → closed)",
            rollback_action=f"re-trip circuit for {config.service_name} to open",
        )
        return RecoveryAction(
            action_id=f"circuit-recovery-{uuid.uuid4().hex[:8]}",
            action_type="circuit_breaker",
            target=config.service_name,
            parameters={
                "current_state": config.state,
                "failure_count": config.failure_count,
                "recovery_timeout_ms": config.recovery_timeout_ms,
            },
            order=order,
            rollback_strategy=strategy,
            trace_id=trace_id,
        )
