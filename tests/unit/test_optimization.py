"""tests/unit/test_optimization.py â?tests for autonomous optimization layer"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from operations.optimization.schemas import (
    OptimizationRecommendation,
    OptimizationReport,
    PromptOptimization,
    OrchestratorPathOpt,
    CachingOptimization,
    VectorIndexOptimization,
    QueryOptimization,
    WorkloadBalancingRec,
)
from operations.optimization.prompt_optimizer import PromptOptimizationRecommender
from operations.optimization.path_optimizer import OrchestratorPathOptimizer
from operations.optimization.cache_optimizer import CachingOptimizer
from operations.optimization.vector_optimizer import VectorIndexOptimizer
from operations.optimization.query_optimizer import QueryOptimizer
from operations.optimization.workload_balancer import WorkloadBalancingRecommender
from operations.optimization.engine import OptimizationEngine
from operations.optimization.reporter import OptimizationReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestOptimizationSchemas:
    def test_recommendation_defaults(self):
        rec = OptimizationRecommendation(recommendation_id="R1", category="prompt", target="test")
        assert rec.approval_required is True
        assert rec.confidence == 0.7

    def test_prompt_optimization(self):
        po = PromptOptimization(recommendation_id="R1", target="p1", prompt_id="p1")
        assert po.category == "prompt"

    def test_path_optimization(self):
        po = OrchestratorPathOpt(recommendation_id="R1", target="main", current_path=["a", "b"])
        assert po.category == "path"

    def test_report_version(self):
        report = OptimizationReport(report_id="OR-001")
        assert report.__version__ == "1.0.0"


# ---------------------------------------------------------------------------
# Prompt
# ---------------------------------------------------------------------------

class TestPromptOptimizationRecommender:
    def test_analyze(self):
        rec = PromptOptimizationRecommender()
        result = rec.analyze("p1", "hello world test", avg_tokens=100)
        assert result.prompt_id == "p1"
        assert result.optimized_tokens < result.current_tokens

    def test_analyze_no_tokens(self):
        rec = PromptOptimizationRecommender()
        result = rec.analyze("p1", "hello world")
        assert result.current_tokens == 0


# ---------------------------------------------------------------------------
# Path
# ---------------------------------------------------------------------------

class TestOrchestratorPathOptimizer:
    def test_analyze_with_duplicates(self):
        opt = OrchestratorPathOptimizer()
        result = opt.analyze("main", ["step_a", "step_b", "step_a", "step_c"])
        assert result.removed_steps >= 1

    def test_analyze_no_duplicates(self):
        opt = OrchestratorPathOptimizer()
        result = opt.analyze("main", ["step_a", "step_b", "step_c"])
        assert result.removed_steps == 0


# ---------------------------------------------------------------------------
# Cache
# ---------------------------------------------------------------------------

class TestCachingOptimizer:
    def test_analyze_low_hit_rate(self):
        opt = CachingOptimizer()
        result = opt.analyze("redis", current_hit_rate=0.3)
        assert result.projected_hit_rate > result.current_hit_rate

    def test_analyze_high_hit_rate(self):
        opt = CachingOptimizer()
        result = opt.analyze("redis", current_hit_rate=0.9)
        assert result.projected_hit_rate == result.current_hit_rate


# ---------------------------------------------------------------------------
# Vector
# ---------------------------------------------------------------------------

class TestVectorIndexOptimizer:
    def test_analyze_large_dimensions(self):
        opt = VectorIndexOptimizer()
        result = opt.analyze("idx1", current_dimensions=2048)
        assert result.recommended_dimensions < result.current_dimensions

    def test_analyze_small_dimensions(self):
        opt = VectorIndexOptimizer()
        result = opt.analyze("idx1", current_dimensions=512)
        assert result.recommended_dimensions == result.current_dimensions


# ---------------------------------------------------------------------------
# Query
# ---------------------------------------------------------------------------

class TestQueryOptimizer:
    def test_analyze(self):
        opt = QueryOptimizer()
        result = opt.analyze("SELECT * FROM x", current_cost=10.0)
        assert result.optimized_cost < result.current_cost

    def test_analyze_zero_cost(self):
        opt = QueryOptimizer()
        result = opt.analyze("SELECT * FROM x")
        assert result.optimized_cost == 0.0


# ---------------------------------------------------------------------------
# Workload
# ---------------------------------------------------------------------------

class TestWorkloadBalancingRecommender:
    def test_analyze(self):
        rec = WorkloadBalancingRecommender()
        result = rec.analyze("w1", {"a": 0.8, "b": 0.2})
        assert result.recommended_distribution["a"] == 0.5
        assert result.recommended_distribution["b"] == 0.5

    def test_analyze_empty(self):
        rec = WorkloadBalancingRecommender()
        result = rec.analyze("w1", {})
        assert result.expected_improvement_pct == 0.0


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestOptimizationEngine:
    def test_singleton(self):
        e1 = OptimizationEngine.get_instance()
        e2 = OptimizationEngine.get_instance()
        assert e1 is e2
        OptimizationEngine.reset_instance()

    def test_analyze_empty(self):
        engine = OptimizationEngine()
        report = engine.analyze()
        assert isinstance(report, OptimizationReport)
        assert report.overall_result == "pending"
        OptimizationEngine.reset_instance()

    def test_analyze_with_data(self):
        engine = OptimizationEngine()
        report = engine.analyze(data={
            "prompts": [{"id": "p1", "text": "hello world", "avg_tokens": 50}],
            "paths": [{"name": "main", "steps": ["a", "b", "a"]}],
            "caches": [{"type": "redis", "hit_rate": 0.4}],
        })
        assert len(report.recommendations) >= 3
        assert report.overall_result == "recommendations_ready"
        OptimizationEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestOptimizationReporter:
    def test_export_json(self):
        report = OptimizationReport(report_id="OR-TEST-001")
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = OptimizationReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "OR-TEST-001"

    def test_export_markdown(self):
        report = OptimizationReport(
            report_id="OR-TEST-002",
            summary="Optimization analysis complete.",
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = OptimizationReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "OR-TEST-002" in content
