from __future__ import annotations

import hashlib
from typing import Optional

from symbiotic.human_ai_ops.schemas import ExplainabilityAugmentation


__version__: str = "1.0.0"


class ExplainabilityAugmenter:
    """Augments AI outputs with explanations to boost operator comprehension."""

    def run(self, data: Optional[dict] = None) -> dict:
        if data is None:
            data = {}

        explanation_type = str(data.get("explanation_type", ""))
        clarity_score = round(float(data.get("clarity_score", 0.0)), 4)
        operator_comprehension = round(float(data.get("operator_comprehension", 0.0)), 4)

        # Clamp
        clarity_score = max(0.0, min(1.0, clarity_score))
        operator_comprehension = max(0.0, min(1.0, operator_comprehension))

        # augmentation_effectiveness = mean of clarity and comprehension
        augmentation_effectiveness = round((clarity_score + operator_comprehension) / 2.0, 4)

        hash_input = f"{explanation_type}|{clarity_score:.4f}|{operator_comprehension:.4f}"
        augmentation_hash = hashlib.sha256(hash_input.encode("utf-8")).hexdigest()

        return {
            "explanation_type": explanation_type,
            "clarity_score": clarity_score,
            "operator_comprehension": operator_comprehension,
            "augmentation_effectiveness": augmentation_effectiveness,
            "augmentation_hash": augmentation_hash,
        }

    def to_schema(self, result: dict) -> ExplainabilityAugmentation:
        return ExplainabilityAugmentation(
            explanation_type=result["explanation_type"],
            clarity_score=result["clarity_score"],
            operator_comprehension=result["operator_comprehension"],
            augmentation_effectiveness=result["augmentation_effectiveness"],
            augmentation_hash=result["augmentation_hash"],
        )
