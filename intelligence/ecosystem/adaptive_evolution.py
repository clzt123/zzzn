"""Adaptive Intelligence Evolution Engine."""

from __future__ import annotations

from typing import Any

from .schemas import AdaptiveIntelligenceEvolution


class AdaptiveIntelligenceEvolutionEngine:
    """Engine for evolving intelligence capabilities with fitness tracking."""

    def evolve(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Evolve an intelligence capability and compute fitness score.

        Args:
            data: Optional dictionary with keys: evolution_id, base_capability,
                  evolved_capability, evolution_rate, generation_count,
                  mutation_signature.

        Returns:
            A dict containing the evolution result with computed fitness score.
        """
        if data is None:
            data = {}

        evolution_id = data.get("evolution_id", "EVO-00000000")
        base_capability = data.get("base_capability", "")
        evolved_capability = data.get("evolved_capability", "")
        evolution_rate = data.get("evolution_rate", 0.0)
        generation_count = data.get("generation_count", 0)
        mutation_signature = data.get("mutation_signature", "")

        # Compute fitness score based on evolution rate and generation count
        fitness_score = min(1.0, evolution_rate * (1.0 + 0.1 * generation_count))

        return {
            "evolution_id": evolution_id,
            "base_capability": base_capability,
            "evolved_capability": evolved_capability,
            "evolution_rate": evolution_rate,
            "fitness_score": round(fitness_score, 4),
            "generation_count": generation_count,
            "mutation_signature": mutation_signature,
        }

    def to_schema(self, result: dict[str, Any]) -> AdaptiveIntelligenceEvolution:
        """Convert evolution result dict to an AdaptiveIntelligenceEvolution schema instance."""
        return AdaptiveIntelligenceEvolution(**result)
