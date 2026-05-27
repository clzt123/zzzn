"""federation/knowledge/embedding_federation — federated embedding aggregation"""

from __future__ import annotations

import uuid

from federation.knowledge.schemas import RegionalEmbeddingFederation


class RegionalEmbeddingFederator:
    """Aggregates embeddings from multiple regions using federated averaging."""

    def federate(
        self,
        region_embeddings: dict[str, list[float]],
        method: str = "federated_averaging",
        weights: dict[str, float] | None = None,
    ) -> RegionalEmbeddingFederation:
        if not region_embeddings:
            return RegionalEmbeddingFederation(
                federation_id=f"ref-{uuid.uuid4().hex[:8]}",
                embedding_dimension=0,
                aggregated_embedding=[],
                participant_regions=0,
            )

        dim = max(len(emb) for emb in region_embeddings.values())
        weights = weights or {r: 1.0 for r in region_embeddings}

        if method == "weighted_average":
            aggregated = self._weighted_average(region_embeddings, weights, dim)
        elif method == "consensus":
            aggregated = self._consensus(region_embeddings, dim)
        else:
            aggregated = self._federated_averaging(region_embeddings, dim)

        divergence = self._compute_divergence(region_embeddings, aggregated)

        return RegionalEmbeddingFederation(
            federation_id=f"ref-{uuid.uuid4().hex[:8]}",
            embedding_dimension=dim,
            region_embeddings=region_embeddings,
            aggregated_embedding=[round(v, 6) for v in aggregated],
            aggregation_method=method,
            divergence_score=round(divergence, 4),
            participant_regions=len(region_embeddings),
        )

    def _federated_averaging(
        self, embeddings: dict[str, list[float]], dim: int
    ) -> list[float]:
        n = len(embeddings)
        result: list[float] = [0.0] * dim
        for emb in embeddings.values():
            for i, v in enumerate(emb):
                if i < dim:
                    result[i] += v
        return [v / n for v in result]

    def _weighted_average(
        self,
        embeddings: dict[str, list[float]],
        weights: dict[str, float],
        dim: int,
    ) -> list[float]:
        total_weight = sum(weights.values())
        result: list[float] = [0.0] * dim
        for region, emb in embeddings.items():
            w = weights.get(region, 1.0) / total_weight
            for i, v in enumerate(emb):
                if i < dim:
                    result[i] += v * w
        return result

    def _consensus(
        self, embeddings: dict[str, list[float]], dim: int
    ) -> list[float]:
        result: list[float] = [0.0] * dim
        for i in range(dim):
            values = sorted(
                emb[i] for emb in embeddings.values() if i < len(emb)
            )
            n = len(values)
            if n == 0:
                result[i] = 0.0
            elif n == 1:
                result[i] = values[0]
            else:
                trimmed = values[1:-1] if n > 2 else values
                result[i] = sum(trimmed) / len(trimmed)
        return result

    def _compute_divergence(
        self,
        embeddings: dict[str, list[float]],
        aggregated: list[float],
    ) -> float:
        if not embeddings or not aggregated:
            return 0.0
        dim = len(aggregated)
        total = 0.0
        count = 0
        for emb in embeddings.values():
            for i, v in enumerate(emb):
                if i < dim:
                    total += abs(v - aggregated[i])
                    count += 1
        return min(1.0, total / count) if count > 0 else 0.0
