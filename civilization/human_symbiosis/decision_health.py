"""CognitiveLoadDecisionHealthMonitor — monitors cognitive load and decision health in human operators."""
from __future__ import annotations

import hashlib

from civilization.human_symbiosis.schemas import PREFIX, CognitiveLoadDecisionHealth


class CognitiveLoadDecisionHealthMonitor:
    """Monitors cognitive load, decision quality, fatigue, and intervention needs."""

    def run(self, data: dict | None = None) -> dict:
        """Monitor cognitive load and decision health from provided data.

        Args:
            data: dict with optional keys: decision_maker_role, cognitive_load_index,
                  decision_quality_score, fatigue_indicators, intervention_recommended,
                  decision_latency_ms, error_rate

        Returns:
            dict with decision health metrics
        """
        if data is None:
            data = {}

        decision_maker_role = data.get("decision_maker_role", "")
        fatigue_indicators = list(data.get("fatigue_indicators", []))
        intervention_recommended = bool(data.get("intervention_recommended", False))
        decision_latency_ms = max(0, int(data.get("decision_latency_ms", 0)))

        cognitive_load_index = max(0.0, min(1.0, float(data.get("cognitive_load_index", 0.0))))
        decision_quality_score = max(0.0, min(1.0, float(data.get("decision_quality_score", 0.0))))
        error_rate = max(0.0, min(1.0, float(data.get("error_rate", 0.0))))

        # Deterministic hash from data content
        hash_content = (
            f"{decision_maker_role}|{cognitive_load_index:.4f}|{decision_quality_score:.4f}|"
            f"{'|'.join(sorted(fatigue_indicators))}|{intervention_recommended}|"
            f"{decision_latency_ms}|{error_rate:.4f}"
        )
        health_hash = hashlib.sha256(hash_content.encode("utf-8")).hexdigest()

        return {
            "decision_maker_role": decision_maker_role,
            "cognitive_load_index": round(cognitive_load_index, 4),
            "decision_quality_score": round(decision_quality_score, 4),
            "fatigue_indicators": fatigue_indicators,
            "intervention_recommended": intervention_recommended,
            "decision_latency_ms": decision_latency_ms,
            "error_rate": round(error_rate, 4),
            "health_hash": health_hash,
        }

    def to_schema(self, result: dict) -> CognitiveLoadDecisionHealth:
        """Convert result dict to CognitiveLoadDecisionHealth schema."""
        return CognitiveLoadDecisionHealth(
            decision_maker_role=result.get("decision_maker_role", ""),
            cognitive_load_index=result.get("cognitive_load_index", 0.0),
            decision_quality_score=result.get("decision_quality_score", 0.0),
            fatigue_indicators=result.get("fatigue_indicators", []),
            intervention_recommended=result.get("intervention_recommended", False),
            decision_latency_ms=result.get("decision_latency_ms", 0),
            error_rate=result.get("error_rate", 0.0),
            health_hash=result.get("health_hash", ""),
        )
