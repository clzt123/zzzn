"""Supra Civilization Cognition Exchange Engine."""

from __future__ import annotations

import hashlib
import uuid
from typing import Any

from .schemas import SupraCivilizationCognitionExchange


class SupraCivilizationCognitionExchangeEngine:
    """Engine for supra-civilization cognition exchange with SHA-256 hashing for exchange integrity."""

    def exchange(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Execute cognition exchange across civilizations and compute coherence.

        Args:
            data: Optional dictionary with keys: exchange_id, participating_civilizations,
                  cognitive_exchange_volume, exchange_coherence, cross_civilization_insights.

        Returns:
            A dict containing exchange results with computed coherence score.
        """
        if data is None:
            data = {}

        exchange_id = data.get("exchange_id", f"IME-EXC-{uuid.uuid4().hex[:8]}")
        participating_civilizations = data.get("participating_civilizations", [])
        cognitive_exchange_volume = max(0, data.get("cognitive_exchange_volume", 0))
        exchange_coherence = data.get("exchange_coherence", 0.0)
        cross_civilization_insights = max(0, data.get("cross_civilization_insights", 0))

        # Generate SHA-256 hash of the exchange payload for integrity
        payload = (
            f"{exchange_id}:{'.'.join(sorted(participating_civilizations))}"
            f":{cognitive_exchange_volume}:{cross_civilization_insights}"
        )
        exchange_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()

        # Compute exchange coherence based on participation, volume, and insights
        if not exchange_coherence:
            participant_factor = min(1.0, len(participating_civilizations) / 5.0)
            volume_factor = min(1.0, cognitive_exchange_volume / 1000.0)
            insight_factor = min(1.0, cross_civilization_insights / 100.0)
            exchange_coherence = round(
                (participant_factor * 0.3) + (volume_factor * 0.35) + (insight_factor * 0.35),
                4,
            )

        return {
            "exchange_id": exchange_id,
            "participating_civilizations": participating_civilizations,
            "cognitive_exchange_volume": cognitive_exchange_volume,
            "exchange_coherence": round(exchange_coherence, 4),
            "cross_civilization_insights": cross_civilization_insights,
            "_exchange_hash": exchange_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> SupraCivilizationCognitionExchange:
        """Convert exchange result dict to a SupraCivilizationCognitionExchange schema instance."""
        schema_data = {k: v for k, v in result.items() if not k.startswith("_")}
        return SupraCivilizationCognitionExchange(**schema_data)
