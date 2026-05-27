"""operations/self_healing/confidence — recovery confidence scoring from history"""

from __future__ import annotations

import uuid
from datetime import datetime

from operations.self_healing.schemas import HealingConfidence


class ConfidenceScorer:
    """Scores recovery confidence based on historical healing success data."""

    def score(
        self,
        healing_id: str = "",
        historical_attempts: int = 0,
        historical_successes: int = 0,
        last_successful_healing: datetime | None = None,
    ) -> HealingConfidence:
        if historical_attempts == 0:
            success_rate = 0.5  # neutral prior
        else:
            success_rate = historical_successes / historical_attempts

        # Confidence combines success rate with recency bonus
        confidence = success_rate
        if last_successful_healing:
            days_since = (datetime.utcnow() - last_successful_healing).days
            if days_since < 7:
                confidence = min(1.0, confidence + 0.1)
            elif days_since > 30:
                confidence = max(0.0, confidence - 0.1)

        hid = healing_id or f"confidence-{uuid.uuid4().hex[:8]}"

        return HealingConfidence(
            healing_id=hid,
            confidence_score=round(confidence, 4),
            historical_success_rate=round(success_rate, 4),
            similar_incidents_count=historical_attempts,
            last_successful_healing=last_successful_healing,
        )
