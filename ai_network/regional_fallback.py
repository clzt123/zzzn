"""ai_network/regional_fallback — regional inference failover"""

from __future__ import annotations

import uuid

from ai_network.schemas import RegionalInferenceFallback


class RegionalInferenceFallbackManager:
    """Manages regional inference failover configurations."""

    def __init__(self) -> None:
        self._fallbacks: dict[str, RegionalInferenceFallback] = {}

    def configure(
        self,
        primary_region: str,
        primary_vendor: str,
        fallback_region: str,
        fallback_vendor: str,
        triggers: list[str] | None = None,
        auto: bool = True,
    ) -> RegionalInferenceFallback:
        fb = RegionalInferenceFallback(
            fallback_id=f"rif-{uuid.uuid4().hex[:8]}",
            primary_region=primary_region,
            primary_vendor=primary_vendor,
            fallback_region=fallback_region,
            fallback_vendor=fallback_vendor,
            trigger_conditions=triggers or ["timeout", "error_rate_high"],
            auto_failover=auto,
        )
        self._fallbacks[fb.fallback_id] = fb
        return fb

    def get_fallback(self, primary_region: str) -> RegionalInferenceFallback | None:
        for fb in self._fallbacks.values():
            if fb.primary_region == primary_region and fb.auto_failover:
                return fb
        return None

    def test_failover(self, fallback_id: str) -> bool:
        fb = self._fallbacks.get(fallback_id)
        if fb:
            fb.failover_tested = True
            return True
        return False

    def list_fallbacks(self) -> list[RegionalInferenceFallback]:
        return list(self._fallbacks.values())
