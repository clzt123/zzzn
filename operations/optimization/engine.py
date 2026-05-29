"""optimization/engine â?singleton optimization engine (recommendation-only)"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

from operations.optimization.schemas import OptimizationReport
from operations.optimization.prompt_optimizer import PromptOptimizationRecommender
from operations.optimization.path_optimizer import OrchestratorPathOptimizer
from operations.optimization.cache_optimizer import CachingOptimizer
from operations.optimization.vector_optimizer import VectorIndexOptimizer
from operations.optimization.query_optimizer import QueryOptimizer
from operations.optimization.workload_balancer import WorkloadBalancingRecommender


class OptimizationEngine:
    """Singleton engine that generates optimization recommendations (approval-gated, never auto-applied)."""

    _instance: OptimizationEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.prompt_opt = PromptOptimizationRecommender()
        self.path_opt = OrchestratorPathOptimizer()
        self.cache_opt = CachingOptimizer()
        self.vector_opt = VectorIndexOptimizer()
        self.query_opt = QueryOptimizer()
        self.workload_opt = WorkloadBalancingRecommender()

    @classmethod
    def get_instance(cls) -> OptimizationEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def analyze(self, data: dict | None = None) -> OptimizationReport:
        data = data or {}
        recs = []

        # Prompt optimization
        for prompt in data.get("prompts", []):
            recs.append(self.prompt_opt.analyze(
                prompt_id=prompt.get("id", "unknown"),
                prompt_text=prompt.get("text", ""),
                avg_tokens=prompt.get("avg_tokens", 0),
            ))

        # Path optimization
        for path in data.get("paths", []):
            recs.append(self.path_opt.analyze(
                path_name=path.get("name", "unknown"),
                steps=path.get("steps", []),
            ))

        # Cache optimization
        for cache in data.get("caches", []):
            recs.append(self.cache_opt.analyze(
                cache_type=cache.get("type", "unknown"),
                current_hit_rate=cache.get("hit_rate", 0.0),
            ))

        # Vector index optimization
        for idx in data.get("vector_indexes", []):
            recs.append(self.vector_opt.analyze(
                index_id=idx.get("id", "unknown"),
                current_dimensions=idx.get("dimensions", 768),
            ))

        # Query optimization
        for query in data.get("queries", []):
            recs.append(self.query_opt.analyze(
                query_pattern=query.get("pattern", "unknown"),
                current_cost=query.get("cost", 0.0),
            ))

        # Workload balancing
        for wl in data.get("workloads", []):
            recs.append(self.workload_opt.analyze(
                workload_id=wl.get("id", "unknown"),
                current_distribution=wl.get("distribution", {}),
            ))

        total_improvement = sum(r.expected_improvement_pct for r in recs) / max(len(recs), 1)

        report_id = f"OPT-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return OptimizationReport(
            report_id=report_id,
            recommendations=recs,
            total_potential_improvement_pct=round(total_improvement, 2),
            summary=f"Generated {len(recs)} optimization recommendations across 6 categories",
            overall_result="recommendations_ready" if recs else "pending",
        )
