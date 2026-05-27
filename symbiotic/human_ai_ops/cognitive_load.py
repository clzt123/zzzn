from __future__ import annotations

import hashlib
from typing import Optional

from symbiotic.human_ai_ops.schemas import CognitiveLoadMeasurement


__version__: str = "1.0.0"


class CognitiveLoadOptimizer:
    """Measures and optimises the cognitive load placed on operators during tasks."""

    def run(self, data: Optional[dict] = None) -> dict:
        if data is None:
            data = {}

        operator_id = str(data.get("operator_id", "anon"))
        task_complexity = round(float(data.get("task_complexity", 0.0)), 4)
        cognitive_load_index = round(float(data.get("cognitive_load_index", 0.0)), 4)
        attention_demand = round(float(data.get("attention_demand", 0.0)), 4)

        # Clamp
        task_complexity = max(0.0, min(1.0, task_complexity))
        cognitive_load_index = max(0.0, min(1.0, cognitive_load_index))
        attention_demand = max(0.0, min(1.0, attention_demand))

        hash_input = f"{operator_id}|{task_complexity:.4f}|{cognitive_load_index:.4f}|{attention_demand:.4f}"
        load_hash = hashlib.sha256(hash_input.encode("utf-8")).hexdigest()

        return {
            "operator_id": operator_id,
            "task_complexity": task_complexity,
            "cognitive_load_index": cognitive_load_index,
            "attention_demand": attention_demand,
            "load_hash": load_hash,
        }

    def to_schema(self, result: dict) -> CognitiveLoadMeasurement:
        return CognitiveLoadMeasurement(
            operator_id=result["operator_id"],
            task_complexity=result["task_complexity"],
            cognitive_load_index=result["cognitive_load_index"],
            attention_demand=result["attention_demand"],
            load_hash=result["load_hash"],
        )
