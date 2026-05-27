"""evaluation/drift/embedding — embedding drift detection via cosine similarity"""

from __future__ import annotations

import math

from evaluation.drift.schemas import EmbeddingDriftResult


class EmbeddingDriftDetector:
    """Detects drift by comparing current embeddings to reference embeddings using cosine similarity."""

    def __init__(self, reference_embeddings: dict[str, list[float]] | None = None, threshold: float = 0.85):
        self.reference_embeddings = reference_embeddings or {}
        self.threshold = threshold

    @staticmethod
    def _cosine_similarity(a: list[float], b: list[float]) -> float:
        if len(a) != len(b) or len(a) == 0:
            return 0.0
        dot = sum(x * y for x, y in zip(a, b))
        norm_a = math.sqrt(sum(x * x for x in a))
        norm_b = math.sqrt(sum(x * x for x in b))
        if norm_a == 0.0 or norm_b == 0.0:
            return 0.0
        return dot / (norm_a * norm_b)

    def detect(self, current_embeddings: dict[str, list[float]]) -> EmbeddingDriftResult:
        """Compare current embeddings against reference and detect drift."""
        similarities: dict[str, float] = {}
        flagged_keys: list[str] = []

        for key, ref_emb in self.reference_embeddings.items():
            cur_emb = current_embeddings.get(key)
            if cur_emb is None:
                flagged_keys.append(key)
                similarities[key] = 0.0
                continue
            sim = self._cosine_similarity(ref_emb, cur_emb)
            similarities[key] = round(sim, 4)
            if sim < self.threshold:
                flagged_keys.append(key)

        # Also flag keys in current but not in reference
        for key in current_embeddings:
            if key not in self.reference_embeddings:
                similarities[key] = 1.0

        if not similarities:
            return EmbeddingDriftResult(threshold=self.threshold)

        mean_sim = sum(similarities.values()) / len(similarities)
        drift_detected = mean_sim < self.threshold or len(flagged_keys) > 0

        return EmbeddingDriftResult(
            cosine_similarities=similarities,
            mean_similarity=round(mean_sim, 4),
            flagged_keys=flagged_keys,
            drift_detected=drift_detected,
            threshold=self.threshold,
        )
