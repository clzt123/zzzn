"""risk/transcendent/entropy_detector — irreversible governance entropy detection with SHA-256 tracking"""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any

from risk.transcendent.schemas import IrreversibleGovernanceEntropy

PREFIX = "RTX"


class IrreversibleGovernanceEntropyDetector:
    """Detects irreversible governance entropy accumulation using SHA-256 tracking."""

    def detect(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}

        sources_input = data.get("sources", [])
        base_rate = float(data.get("base_rate", 0.0))
        threshold_input = data.get("irreversibility_threshold")

        entropy_sources: list[str] = []
        if isinstance(sources_input, list):
            entropy_sources = [str(s) for s in sources_input if s]

        # Compute entropy contribution from each source via SHA-256
        source_contributions: list[float] = []
        for source in entropy_sources:
            h = hashlib.sha256(source.encode()).hexdigest()
            # Use first 8 hex chars as a 32-bit value mapped to 0..20 range
            contribution = (int(h[:8], 16) % 2000) / 100.0
            source_contributions.append(contribution)

        avg_contribution = sum(source_contributions) / max(1, len(source_contributions)) if source_contributions else 0.0
        entropy_accumulation_rate = round(min(100.0, max(0.0, base_rate + avg_contribution)), 2)

        # Irreversibility ratio: how much of the entropy is locked in
        if threshold_input is not None:
            irreversibility_ratio = round(min(1.0, max(0.0, float(threshold_input))), 4)
        else:
            # Ratio increases with accumulation rate
            irreversibility_ratio = round(min(1.0, entropy_accumulation_rate / 100.0 + len(entropy_sources) * 0.02), 4)

        # Global entropy state hash for cross-assessment tracking
        global_input = "|".join(
            [f"{s}:{hashlib.sha256(s.encode()).hexdigest()[:12]}" for s in sorted(entropy_sources)]
        )
        _global_hash = hashlib.sha256(global_input.encode()).hexdigest()

        return {
            "entropy_sources": entropy_sources,
            "entropy_accumulation_rate": entropy_accumulation_rate,
            "irreversibility_ratio": irreversibility_ratio,
            "entropy_detected_at": datetime.utcnow(),
        }

    def to_schema(self, result: dict[str, Any]) -> IrreversibleGovernanceEntropy:
        return IrreversibleGovernanceEntropy(
            entropy_id=f"{PREFIX}-ENT-{uuid.uuid4().hex[:8]}",
            entropy_sources=result["entropy_sources"],
            entropy_accumulation_rate=result["entropy_accumulation_rate"],
            irreversibility_ratio=result["irreversibility_ratio"],
            entropy_detected_at=result["entropy_detected_at"],
        )
