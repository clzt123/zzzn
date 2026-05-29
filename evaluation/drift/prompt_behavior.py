"""evaluation/drift/prompt_behavior — prompt response embedding shift detection"""

from __future__ import annotations

import math

from evaluation.drift.schemas import PromptBehaviorDrift


class PromptBehaviorDriftDetector:
    """Detects shifts in prompt response behavior by comparing embedding vectors over time."""

    def __init__(self, threshold: float = 0.3):
        self.threshold = threshold

    @staticmethod
    def _euclidean_distance(a: list[float], b: list[float]) -> float:
        return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))

    def detect(
        self,
        historical_embeddings: list[list[float]],
        current_embedding: list[float],
    ) -> PromptBehaviorDrift:
        """Detect behavioral drift by comparing current embedding against historical distribution."""
        if not historical_embeddings or not current_embedding:
            return PromptBehaviorDrift()

        # Compute pairwise distances among historical embeddings
        n = len(historical_embeddings)
        historical_distances: list[float] = []
        for i in range(n):
            for j in range(i + 1, n):
                historical_distances.append(
                    self._euclidean_distance(historical_embeddings[i], historical_embeddings[j])
                )

        mean_pairwise = sum(historical_distances) / len(historical_distances) if historical_distances else 0.0

        # Compute centroid of historical embeddings
        dim = len(historical_embeddings[0])
        centroid = [0.0] * dim
        for emb in historical_embeddings:
            for i in range(dim):
                centroid[i] += emb[i]
        centroid = [c / n for c in centroid]

        current_distance = self._euclidean_distance(centroid, current_embedding)

        shift_magnitude = max(0.0, current_distance - mean_pairwise)
        drift_detected = shift_magnitude > self.threshold * mean_pairwise if mean_pairwise > 0 else current_distance > self.threshold

        return PromptBehaviorDrift(
            mean_pairwise_distance=round(mean_pairwise, 4),
            current_distance=round(current_distance, 4),
            shift_magnitude=round(shift_magnitude, 4),
            drift_detected=drift_detected,
            threshold=self.threshold,
        )
