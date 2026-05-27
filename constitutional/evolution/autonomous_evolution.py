"""AutonomousConstitutionalEvolutionEngine — evolves constitution across generations."""
from __future__ import annotations

import hashlib
from typing import Any

from constitutional.evolution.schemas import AutonomousConstitutionalEvolution


class AutonomousConstitutionalEvolutionEngine:
    """Evolves a constitution autonomously across successive generations.

    Tracks mutation events, computes survival and fitness scores based on
    the set of articles and amendments provided.
    """

    def evolve(self, data: dict[str, Any]) -> dict[str, Any]:
        """Evolve the constitution through one generation.

        Parameters
        ----------
        data : dict
            Expected keys:
            - articles (list[str])
            - amendments (list[str])
            - generation (int, default 0)
            - base_survival_score (float, default 0.0)

        Returns
        -------
        dict[str, Any]
        """
        articles: list[str] = list(data.get("articles", []))
        amendments: list[str] = list(data.get("amendments", []))
        generation: int = int(data.get("generation", 0))
        base_survival_score: float = float(data.get("base_survival_score", 0.0))

        # Build mutation events from amendments
        mutation_events: list[str] = []
        for amd in amendments:
            mutation_events.append(f"gen{generation}:{amd[:80]}")

        # Compute survival score based on article count and amendments
        if articles:
            survival_score = round(
                base_survival_score + (len(amendments) / max(len(articles), 1)) * 0.1,
                4,
            )
        else:
            survival_score = base_survival_score

        # Evolution fitness: weighted combination
        evolution_fitness = round(
            (survival_score * 0.6)
            + (len(mutation_events) * 0.02 if mutation_events else 0.1),
            4,
        )

        # Hash the combined articles for lineage tracking
        content = "".join(articles) + "".join(mutation_events)
        content_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()

        result = {
            "evolution_id": data.get("evolution_id", ""),
            "evolution_generation": generation + 1,
            "mutation_events": mutation_events,
            "survival_score": survival_score,
            "evolution_fitness": evolution_fitness,
            "_content_hash": content_hash,
        }
        return result

    def to_schema(self, result: dict[str, Any]) -> AutonomousConstitutionalEvolution:
        """Convert a result dict into an AutonomousConstitutionalEvolution model."""
        schema_data = {k: v for k, v in result.items() if not k.startswith("_")}
        return AutonomousConstitutionalEvolution(**schema_data)
