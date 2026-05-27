"""AdaptiveMutationController — controls mutation rates adaptively."""
from __future__ import annotations

import hashlib
from typing import Any

from constitutional.evolution.schemas import AdaptiveMutationControl


class AdaptiveMutationController:
    """Adaptively controls constitutional mutation rates based on stability signals.

    Adjusts the mutation rate up or down depending on control effectiveness
    and the mutation history provided.
    """

    def control(self, data: dict[str, Any]) -> dict[str, Any]:
        """Compute adaptive mutation control parameters.

        Parameters
        ----------
        data : dict
            Expected keys:
            - mutation_history (list[str]) — past mutation identifiers
            - stability_signals (list[float]) — stability measurements
            - base_rate (float, default 0.01) — starting mutation rate
            - target_stability (float, default 0.5) — desired stability level

        Returns
        -------
        dict[str, Any]
        """
        mutation_history: list[str] = list(data.get("mutation_history", []))
        stability_signals: list[float] = list(data.get("stability_signals", []))
        base_rate: float = float(data.get("base_rate", 0.01))
        target_stability: float = float(data.get("target_stability", 0.5))

        # Compute average stability from signals
        avg_stability: float = 0.0
        if stability_signals:
            avg_stability = sum(stability_signals) / len(stability_signals)

        # Adjust mutation rate: higher stability -> lower rate (and vice versa)
        if avg_stability >= target_stability:
            mutation_rate = round(base_rate * 0.8, 6)
        else:
            mutation_rate = round(base_rate * 1.2, 6)

        # Clamp to reasonable bounds
        mutation_rate = max(0.001, min(0.5, mutation_rate))

        # Mutation stability: how stable the mutation process is
        mutation_stability: float = round(min(1.0, avg_stability), 4)

        # Control effectiveness: how well the controller is working
        control_effectiveness: float = round(
            1.0 - abs(mutation_rate - base_rate) / max(base_rate, 0.001), 4
        )

        # Hash mutation history for tracking
        hash_input = "".join(mutation_history) + str(stability_signals)
        control_hash = hashlib.sha256(hash_input.encode("utf-8")).hexdigest()

        # Derive controlled mutations list
        controlled_mutations: list[str] = list(mutation_history[:10])

        result = {
            "control_id": data.get("control_id", ""),
            "mutation_rate": mutation_rate,
            "controlled_mutations": controlled_mutations,
            "mutation_stability": mutation_stability,
            "control_effectiveness": control_effectiveness,
            "_control_hash": control_hash,
            "_avg_stability": avg_stability,
        }
        return result

    def to_schema(self, result: dict[str, Any]) -> AdaptiveMutationControl:
        """Convert a result dict into an AdaptiveMutationControl model."""
        schema_data = {k: v for k, v in result.items() if not k.startswith("_")}
        return AdaptiveMutationControl(**schema_data)
