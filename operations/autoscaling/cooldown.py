"""operations/autoscaling/cooldown — policy-enforced cooldown windows"""

from __future__ import annotations

import uuid
from datetime import datetime

from operations.autoscaling.schemas import CooldownConfig


class CooldownManager:
    """Manages cooldown windows to prevent scaling oscillation."""

    def create(
        self,
        scale_up_cooldown_seconds: int = 300,
        scale_down_cooldown_seconds: int = 600,
    ) -> CooldownConfig:
        return CooldownConfig(
            config_id=f"cooldown-{uuid.uuid4().hex[:8]}",
            scale_up_cooldown_seconds=scale_up_cooldown_seconds,
            scale_down_cooldown_seconds=scale_down_cooldown_seconds,
        )

    def record_scale_up(self, config: CooldownConfig) -> None:
        config.last_scale_up = datetime.utcnow()

    def record_scale_down(self, config: CooldownConfig) -> None:
        config.last_scale_down = datetime.utcnow()

    def can_scale_up(self, config: CooldownConfig) -> bool:
        if config.last_scale_up is None:
            return True
        elapsed = (datetime.utcnow() - config.last_scale_up).total_seconds()
        return elapsed >= config.scale_up_cooldown_seconds

    def can_scale_down(self, config: CooldownConfig) -> bool:
        if config.last_scale_down is None:
            return True
        elapsed = (datetime.utcnow() - config.last_scale_down).total_seconds()
        return elapsed >= config.scale_down_cooldown_seconds

    def remaining_cooldown_up(self, config: CooldownConfig) -> float:
        if config.last_scale_up is None:
            return 0.0
        elapsed = (datetime.utcnow() - config.last_scale_up).total_seconds()
        return max(0.0, config.scale_up_cooldown_seconds - elapsed)

    def remaining_cooldown_down(self, config: CooldownConfig) -> float:
        if config.last_scale_down is None:
            return 0.0
        elapsed = (datetime.utcnow() - config.last_scale_down).total_seconds()
        return max(0.0, config.scale_down_cooldown_seconds - elapsed)
