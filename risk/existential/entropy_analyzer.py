"""risk/existential/entropy_analyzer — constitutional entropy analysis with SHA-256 tracking"""

from __future__ import annotations

import hashlib
import uuid
from typing import Any

from risk.existential.schemas import ConstitutionalEntropyAnalysis

PREFIX = "REX"


class ConstitutionalEntropyAnalyzer:
    """Analyzes constitutional entropy rate, acceleration, and irreversibility thresholds using SHA-256."""

    def analyze(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}

        entropy_sources_input = data.get("sources", [])
        base_entropy = float(data.get("base_entropy", 0.0))
        acceleration_input = float(data.get("acceleration", 0.0))
        threshold_input = data.get("irreversibility_threshold")

        # Entropy sources
        entropy_sources: list[str] = []
        if isinstance(entropy_sources_input, list):
            entropy_sources = [str(s) for s in entropy_sources_input if s]

        # Compute entropy rate using SHA-256 for each source
        source_hashes: list[int] = []
        for source in entropy_sources:
            h = hashlib.sha256(source.encode()).hexdigest()
            # Use first 8 hex chars as a 32-bit entropy contribution
            source_hashes.append(int(h[:8], 16) % 100)

        hash_contribution = sum(source_hashes) / max(1, len(source_hashes)) if source_hashes else 0.0
        entropy_rate = min(100.0, round(max(0.0, base_entropy + hash_contribution * 0.3), 2))

        # Entropy acceleration
        entropy_acceleration = min(100.0, round(max(0.0, acceleration_input + len(entropy_sources) * 1.5), 2))

        # Irreversibility threshold
        if threshold_input is not None:
            irreversibility_threshold = min(100.0, max(0.0, float(threshold_input)))
        else:
            # Threshold increases with entropy acceleration
            irreversibility_threshold = round(min(100.0, 30.0 + entropy_acceleration * 0.5), 2)

        # Global entropy hash for tracking state across analyses
        global_input = "|".join([f"{s}:{hashlib.sha256(s.encode()).hexdigest()[:12]}" for s in sorted(entropy_sources)])
        _ = hashlib.sha256(global_input.encode()).hexdigest()

        return {
            "entropy_sources": entropy_sources,
            "entropy_rate": entropy_rate,
            "entropy_acceleration": entropy_acceleration,
            "irreversibility_threshold": irreversibility_threshold,
        }

    def to_schema(self, result: dict[str, Any]) -> ConstitutionalEntropyAnalysis:
        return ConstitutionalEntropyAnalysis(
            entropy_id=f"{PREFIX}-ENT-{uuid.uuid4().hex[:8]}",
            entropy_sources=result["entropy_sources"],
            entropy_rate=result["entropy_rate"],
            entropy_acceleration=result["entropy_acceleration"],
            irreversibility_threshold=result["irreversibility_threshold"],
        )
