"""optimization/schemas — typed schemas for autonomous optimization"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class OptimizationRecommendation(BaseModel):
    """A single optimization recommendation (never auto-applied)."""

    recommendation_id: str
    __version__: str = "1.0.0"

    category: Literal["prompt", "path", "cache", "vector", "query", "workload"]
    target: str
    current_state: str = ""
    recommended_state: str = ""
    expected_improvement_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    confidence: float = Field(default=0.7, ge=0.0, le=1.0)
    approval_required: bool = True


class PromptOptimization(OptimizationRecommendation):
    """Prompt-specific optimization recommendation."""

    prompt_id: str = ""
    current_tokens: int = 0
    optimized_tokens: int = 0
    category: Literal["prompt", "path", "cache", "vector", "query", "workload"] = "prompt"


class OrchestratorPathOpt(OptimizationRecommendation):
    """Orchestrator path optimization recommendation."""

    current_path: list[str] = Field(default_factory=list)
    recommended_path: list[str] = Field(default_factory=list)
    removed_steps: int = 0
    category: Literal["prompt", "path", "cache", "vector", "query", "workload"] = "path"


class CachingOptimization(OptimizationRecommendation):
    """Cache hit-rate optimization recommendation."""

    cache_type: str = ""
    current_hit_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    projected_hit_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    category: Literal["prompt", "path", "cache", "vector", "query", "workload"] = "cache"


class VectorIndexOptimization(OptimizationRecommendation):
    """Vector index optimization recommendation."""

    index_id: str = ""
    current_dimensions: int = 0
    recommended_dimensions: int = 0
    category: Literal["prompt", "path", "cache", "vector", "query", "workload"] = "vector"


class QueryOptimization(OptimizationRecommendation):
    """Query plan optimization recommendation."""

    query_pattern: str = ""
    current_cost: float = 0.0
    optimized_cost: float = 0.0
    category: Literal["prompt", "path", "cache", "vector", "query", "workload"] = "query"


class WorkloadBalancingRec(OptimizationRecommendation):
    """Workload distribution recommendation."""

    current_distribution: dict[str, float] = Field(default_factory=dict)
    recommended_distribution: dict[str, float] = Field(default_factory=dict)
    category: Literal["prompt", "path", "cache", "vector", "query", "workload"] = "workload"


class OptimizationReport(BaseModel):
    """Complete optimization analysis report."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    recommendations: list[OptimizationRecommendation] = Field(default_factory=list)
    total_potential_improvement_pct: float = Field(default=0.0, ge=0.0)
    approved_count: int = 0
    rejected_count: int = 0
    summary: str = ""
    overall_result: Literal["pending", "recommendations_ready", "approved", "applied"] = "pending"
