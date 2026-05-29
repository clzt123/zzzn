"""operations/degradation/sse_degradation — step-based SSE degradation"""

from __future__ import annotations

import uuid

from operations.degradation.schemas import DegradationAction, SSEGracefulDegradation


class SSEGracefulDegrader:
    """Manages graceful SSE degradation steps."""

    def configure(
        self,
        max_reconnect_attempts: int = 3,
        reduce_connections_to: int = 100,
        disable_new_connections: bool = False,
    ) -> SSEGracefulDegradation:
        return SSEGracefulDegradation(
            config_id=f"sse-degrade-{uuid.uuid4().hex[:8]}",
            max_reconnect_attempts=max_reconnect_attempts,
            reduce_connections_to=reduce_connections_to,
            disable_new_connections=disable_new_connections,
        )

    def degrade(self, config: SSEGracefulDegradation) -> DegradationAction:
        return DegradationAction(
            action_id=f"sse-degrade-action-{uuid.uuid4().hex[:8]}",
            action_type="sse_degrade",
            target="sse-gateway",
            parameters={
                "max_reconnect_attempts": config.max_reconnect_attempts,
                "reduce_connections_to": config.reduce_connections_to,
                "disable_new_connections": config.disable_new_connections,
            },
            human_approval_required=True,
            revertible=True,
            reversion_action="restore_sse_connections",
        )

    def restore(self) -> DegradationAction:
        return DegradationAction(
            action_id=f"sse-restore-action-{uuid.uuid4().hex[:8]}",
            action_type="restore",
            target="sse-gateway",
            parameters={"action": "restore_sse_connections"},
            human_approval_required=False,
            revertible=True,
            reversion_action="",
        )
