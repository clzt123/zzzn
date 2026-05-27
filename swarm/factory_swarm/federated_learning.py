from __future__ import annotations

import hashlib
from typing import Any, Optional

from .schemas import FederatedLearningRound


class FederatedLearningCoordinator:
    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        src = data or {}
        factory_count = max(0, int(src.get("factory_count", 0)))
        model_updates: list[str] = list(src.get("model_updates", []))
        aggregation_method = str(src.get("aggregation_method", ""))
        round_accuracy = max(0.0, min(1.0, float(src.get("round_accuracy", 0.0))))
        privacy_budget = max(0.0, float(src.get("privacy_budget", 0.0)))

        hash_input = "|".join([
            str(factory_count),
            ",".join(sorted(model_updates)),
            aggregation_method,
            str(round(round_accuracy, 4)),
            str(round(privacy_budget, 4)),
        ])
        learning_round_hash = hashlib.sha256(hash_input.encode()).hexdigest()

        return {
            "factory_count": factory_count,
            "model_updates": model_updates,
            "aggregation_method": aggregation_method,
            "round_accuracy": round(round_accuracy, 4),
            "privacy_budget": round(privacy_budget, 4),
            "learning_round_hash": learning_round_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> FederatedLearningRound:
        return FederatedLearningRound(
            factory_count=result.get("factory_count", 0),
            model_updates=result.get("model_updates", []),
            aggregation_method=result.get("aggregation_method", ""),
            round_accuracy=result.get("round_accuracy", 0.0),
            privacy_budget=result.get("privacy_budget", 0.0),
            learning_round_hash=result.get("learning_round_hash", ""),
        )
