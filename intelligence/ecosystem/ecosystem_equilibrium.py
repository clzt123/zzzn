"""Ecosystem Equilibrium Analyzer."""

from __future__ import annotations

from typing import Any

from .schemas import EcosystemEquilibrium


class EcosystemEquilibriumAnalyzer:
    """Analyzes ecosystem equilibrium with stability margin computation."""

    def analyze(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyze equilibrium data and compute stability margin.

        Args:
            data: Optional dictionary with keys: equilibrium_id, ecosystem_size,
                  equilibrium_score, perturbation_count, recovery_time_ms.

        Returns:
            A dict containing the equilibrium analysis with computed stability margin.
        """
        if data is None:
            data = {}

        equilibrium_id = data.get("equilibrium_id", "EQB-00000000")
        ecosystem_size = data.get("ecosystem_size", 1)
        equilibrium_score = data.get("equilibrium_score", 0.0)
        perturbation_count = data.get("perturbation_count", 0)
        recovery_time_ms = data.get("recovery_time_ms", 0.0)

        # Compute stability margin: higher equilibrium and lower recovery time = more stable
        if recovery_time_ms > 0:
            stability_margin = equilibrium_score / (1.0 + recovery_time_ms / 1000.0)
        else:
            stability_margin = equilibrium_score

        # Reduce stability based on perturbation count
        perturbation_penalty = min(0.5, perturbation_count * 0.05)
        stability_margin = max(0.0, stability_margin - perturbation_penalty)

        return {
            "equilibrium_id": equilibrium_id,
            "ecosystem_size": ecosystem_size,
            "equilibrium_score": equilibrium_score,
            "perturbation_count": perturbation_count,
            "recovery_time_ms": recovery_time_ms,
            "stability_margin": round(stability_margin, 4),
        }

    def to_schema(self, result: dict[str, Any]) -> EcosystemEquilibrium:
        """Convert equilibrium analysis result dict to an EcosystemEquilibrium schema instance."""
        return EcosystemEquilibrium(**result)
