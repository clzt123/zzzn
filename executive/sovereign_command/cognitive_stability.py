"""executive/sovereign_command/cognitive_stability.py — worldwide cognitive stability analyzer"""

from __future__ import annotations

import uuid

from executive.sovereign_command.schemas import WorldwideCognitiveStability


class WorldwideCognitiveStabilityAnalyzer:
    """Assesses worldwide cognitive stability across the enterprise neural fabric."""

    def analyze(self, data: dict | None = None) -> dict:
        data = data or {}
        load = data.get("cognitive_load", 0.0)
        health = data.get("neural_health", 100.0)
        coherence = data.get("cross_domain_coherence", 100.0)
        conflicts = data.get("semantic_conflicts", 0)

        stability = (health * 0.40 + coherence * 0.40 + max(0, 100 - load) * 0.20) - conflicts * 2

        return {
            "cognitive_load_score": load,
            "neural_fabric_health": health,
            "cross_domain_coherence_pct": coherence,
            "semantic_conflict_count": conflicts,
            "stability_index": round(max(0.0, min(100.0, stability)), 2),
        }

    def to_schema(self, result: dict) -> WorldwideCognitiveStability:
        return WorldwideCognitiveStability(
            stability_id=f"ESC-WCS-{uuid.uuid4().hex[:8]}",
            cognitive_load_score=result.get("cognitive_load_score", 0.0),
            neural_fabric_health=result.get("neural_fabric_health", 100.0),
            cross_domain_coherence_pct=result.get("cross_domain_coherence_pct", 100.0),
            semantic_conflict_count=result.get("semantic_conflict_count", 0),
            stability_index=result.get("stability_index", 100.0),
        )
