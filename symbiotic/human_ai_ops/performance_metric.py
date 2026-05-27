from __future__ import annotations

import hashlib
from typing import Optional

from symbiotic.human_ai_ops.schemas import SymbioticPerformanceMetric


__version__: str = "1.0.0"


class SymbioticPerformanceMeasurer:
    """Measures performance of human-only, AI-only, and symbiotic (collaborative) modes."""

    def run(self, data: Optional[dict] = None) -> dict:
        if data is None:
            data = {}

        metric_name = str(data.get("metric_name", ""))
        human_only_performance = round(float(data.get("human_only_performance", 0.0)), 4)
        ai_only_performance = round(float(data.get("ai_only_performance", 0.0)), 4)
        symbiotic_performance = round(float(data.get("symbiotic_performance", 0.0)), 4)

        # Clamp
        human_only_performance = max(0.0, min(1.0, human_only_performance))
        ai_only_performance = max(0.0, min(1.0, ai_only_performance))
        symbiotic_performance = max(0.0, min(1.0, symbiotic_performance))

        # performance_boost = symbiotic - max(human_only, ai_only)
        performance_boost = round(symbiotic_performance - max(human_only_performance, ai_only_performance), 4)
        performance_boost = max(-1.0, min(1.0, performance_boost))

        hash_input = f"{metric_name}|{human_only_performance:.4f}|{ai_only_performance:.4f}|{symbiotic_performance:.4f}"
        metric_hash = hashlib.sha256(hash_input.encode("utf-8")).hexdigest()

        return {
            "metric_name": metric_name,
            "human_only_performance": human_only_performance,
            "ai_only_performance": ai_only_performance,
            "symbiotic_performance": symbiotic_performance,
            "performance_boost": performance_boost,
            "metric_hash": metric_hash,
        }

    def to_schema(self, result: dict) -> SymbioticPerformanceMetric:
        return SymbioticPerformanceMetric(
            metric_name=result["metric_name"],
            human_only_performance=result["human_only_performance"],
            ai_only_performance=result["ai_only_performance"],
            symbiotic_performance=result["symbiotic_performance"],
            performance_boost=result["performance_boost"],
            metric_hash=result["metric_hash"],
        )
