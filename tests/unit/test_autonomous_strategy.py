"""tests/unit/test_autonomous_strategy.py — tests for autonomous strategy engine"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from strategy.schemas import (
    AdaptiveScalingStrategy,
    DynamicDegradationPlan,
    RecoveryStrategyOptimization,
    VendorStrategySimulation,
    OperationalPostureOptimization,
    LongHorizonReliabilityPlan,
    StrategyRecommendation,
    AutonomousStrategyReport,
)
from strategy.scaling_strategist import AdaptiveScalingStrategist
from strategy.degradation_planner import DynamicDegradationPlanner
from strategy.recovery_optimizer import RecoveryStrategyOptimizer
from strategy.vendor_simulator import VendorStrategySimulator
from strategy.posture_optimizer import OperationalPostureOptimizer
from strategy.horizon_planner import LongHorizonReliabilityPlanner
from strategy.engine import AutonomousStrategyEngine
from strategy.reporter import AutonomousStrategyReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestStrategySchemas:
    def test_scaling_defaults(self):
        s = AdaptiveScalingStrategy(strategy_id="S-001")
        assert s.scaling_direction == "hold"
        assert s.confidence == 50.0

    def test_degradation_defaults(self):
        d = DynamicDegradationPlan(plan_id="D-001")
        assert d.degradation_levels == []
        assert d.current_level == 0

    def test_recovery_defaults(self):
        r = RecoveryStrategyOptimization(optimization_id="R-001")
        assert r.improvement_pct == 0.0

    def test_vendor_defaults(self):
        v = VendorStrategySimulation(simulation_id="V-001")
        assert v.vendors_evaluated == 0

    def test_recommendation_approval_required(self):
        rec = StrategyRecommendation(recommendation_id="REC-001")
        assert rec.approval_required is True

    def test_report_version(self):
        report = AutonomousStrategyReport(report_id="STR-TEST")
        assert report.__version__ == "1.0.0"


# ---------------------------------------------------------------------------
# AdaptiveScalingStrategist
# ---------------------------------------------------------------------------

class TestAdaptiveScalingStrategist:
    def test_scale_up_under_load(self):
        strategist = AdaptiveScalingStrategist()
        result = strategist.analyze({
            "component": "api-gateway", "current_scale": 2,
            "cpu_utilization_pct": 90.0, "memory_utilization_pct": 85.0,
            "request_rate_per_sec": 500, "max_capacity_per_instance": 200,
        })
        assert result["scaling_direction"] == "up"
        assert result["recommended_scale"] > 2

    def test_scale_down_underutilized(self):
        strategist = AdaptiveScalingStrategist()
        result = strategist.analyze({
            "component": "worker", "current_scale": 5,
            "cpu_utilization_pct": 20.0, "memory_utilization_pct": 25.0,
            "request_rate_per_sec": 50, "max_capacity_per_instance": 200,
        })
        assert result["scaling_direction"] == "down"

    def test_hold_stable(self):
        strategist = AdaptiveScalingStrategist()
        result = strategist.analyze({
            "component": "stable-svc", "current_scale": 3,
            "cpu_utilization_pct": 55.0, "memory_utilization_pct": 50.0,
            "request_rate_per_sec": 200, "max_capacity_per_instance": 200,
        })
        assert result["scaling_direction"] == "hold"

    def test_to_schema(self):
        strategist = AdaptiveScalingStrategist()
        result = strategist.analyze({"component": "test", "current_scale": 1, "cpu_utilization_pct": 50})
        schema = strategist.to_schema(result)
        assert isinstance(schema, AdaptiveScalingStrategy)


# ---------------------------------------------------------------------------
# DynamicDegradationPlanner
# ---------------------------------------------------------------------------

class TestDynamicDegradationPlanner:
    def test_plan(self):
        planner = DynamicDegradationPlanner()
        result = planner.plan({"service_id": "payment-api", "criticality": "high"})
        assert len(result["degradation_levels"]) == 4
        assert len(result["trigger_conditions"]) > 0
        assert len(result["rollback_criteria"]) > 0

    def test_to_schema(self):
        planner = DynamicDegradationPlanner()
        result = planner.plan({"service_id": "auth-svc"})
        schema = planner.to_schema(result)
        assert isinstance(schema, DynamicDegradationPlan)


# ---------------------------------------------------------------------------
# RecoveryStrategyOptimizer
# ---------------------------------------------------------------------------

class TestRecoveryStrategyOptimizer:
    def test_optimize(self):
        optimizer = RecoveryStrategyOptimizer()
        result = optimizer.optimize({
            "current_strategy": "manual-failover",
            "current_mttr_min": 30.0, "current_mttd_min": 10.0,
        })
        assert result["optimized_strategy"] != "manual-failover"
        assert result["improvement_pct"] > 0

    def test_to_schema(self):
        optimizer = RecoveryStrategyOptimizer()
        result = optimizer.optimize({"current_strategy": "manual-failover"})
        schema = optimizer.to_schema(result)
        assert isinstance(schema, RecoveryStrategyOptimization)


# ---------------------------------------------------------------------------
# VendorStrategySimulator
# ---------------------------------------------------------------------------

class TestVendorStrategySimulator:
    def test_simulate(self):
        simulator = VendorStrategySimulator()
        result = simulator.simulate({"vendors": [
            {"name": "Vendor-A", "cost": 5000, "reliability": 99.9, "compliance": 95.0, "performance": 95.0},
            {"name": "Vendor-B", "cost": 4800, "reliability": 95.0, "compliance": 80.0, "performance": 70.0},
        ]})
        assert result["vendors_evaluated"] == 2
        assert result["recommended_vendor"] == "Vendor-A"

    def test_to_schema(self):
        simulator = VendorStrategySimulator()
        result = simulator.simulate({"vendors": [{"name": "V", "cost": 1000, "reliability": 95.0, "compliance": 90.0, "performance": 80.0}]})
        schema = simulator.to_schema(result)
        assert isinstance(schema, VendorStrategySimulation)


# ---------------------------------------------------------------------------
# OperationalPostureOptimizer
# ---------------------------------------------------------------------------

class TestOperationalPostureOptimizer:
    def test_optimize(self):
        optimizer = OperationalPostureOptimizer()
        result = optimizer.optimize({
            "current_posture": "balanced", "target_priority": "reliability",
            "services": ["svc-a", "svc-b"],
        })
        assert result["recommended_posture"] == "hardened"

    def test_to_schema(self):
        optimizer = OperationalPostureOptimizer()
        result = optimizer.optimize({"current_posture": "balanced", "target_priority": "cost"})
        schema = optimizer.to_schema(result)
        assert isinstance(schema, OperationalPostureOptimization)


# ---------------------------------------------------------------------------
# LongHorizonReliabilityPlanner
# ---------------------------------------------------------------------------

class TestLongHorizonReliabilityPlanner:
    def test_plan(self):
        planner = LongHorizonReliabilityPlanner()
        result = planner.plan({
            "horizon_months": 12, "current_reliability": 99.5,
            "target_reliability": 99.99, "annual_budget": 100000.0,
        })
        assert len(result["milestones"]) == 3
        assert result["projected_reliability"] > 99.5

    def test_to_schema(self):
        planner = LongHorizonReliabilityPlanner()
        result = planner.plan({"horizon_months": 6, "current_reliability": 99.0, "target_reliability": 99.9, "annual_budget": 50000})
        schema = planner.to_schema(result)
        assert isinstance(schema, LongHorizonReliabilityPlan)


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestAutonomousStrategyEngine:
    def test_singleton(self):
        e1 = AutonomousStrategyEngine.get_instance()
        e2 = AutonomousStrategyEngine.get_instance()
        assert e1 is e2
        AutonomousStrategyEngine.reset_instance()

    def test_assess(self):
        engine = AutonomousStrategyEngine()
        report = engine.assess(data={
            "scaling_data": {"component": "api", "current_scale": 2, "cpu_utilization_pct": 90, "request_rate_per_sec": 500, "max_capacity_per_instance": 200},
            "degradation_data": {"service_id": "payment"},
            "recovery_data": {"current_strategy": "manual-failover", "current_mttr_min": 30.0},
            "vendor_data": {"vendors": [{"name": "V1", "cost": 5000, "reliability": 99.9, "compliance": 95.0, "performance": 90.0}]},
            "posture_data": {"current_posture": "balanced", "target_priority": "reliability"},
            "horizon_data": {"horizon_months": 12, "current_reliability": 99.5, "target_reliability": 99.99, "annual_budget": 100000},
        })
        assert isinstance(report, AutonomousStrategyReport)
        assert len(report.scaling_strategies) == 1
        assert len(report.degradation_plans) == 1
        assert len(report.recovery_optimizations) == 1
        assert len(report.vendor_simulations) == 1
        assert len(report.horizon_plans) == 1
        assert len(report.recommendations) >= 1
        AutonomousStrategyEngine.reset_instance()

    def test_assess_empty(self):
        engine = AutonomousStrategyEngine()
        report = engine.assess({})
        assert isinstance(report, AutonomousStrategyReport)
        assert report.summary == "No data available"
        AutonomousStrategyEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestAutonomousStrategyReporter:
    def _make_report(self) -> AutonomousStrategyReport:
        scaling = [AdaptiveScalingStrategy(strategy_id="S-001", target_component="api", scaling_direction="up", confidence=85.0)]
        recs = [StrategyRecommendation(recommendation_id="R1", strategy_type="scaling", title="Scale up", description="Increase api")]
        return AutonomousStrategyReport(
            report_id="STR-TEST-001",
            scaling_strategies=scaling,
            recommendations=recs,
            summary="Test strategy report.",
            overall_strategy_score=85.0,
        )

    def test_export_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = AutonomousStrategyReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "STR-TEST-001"

    def test_export_markdown(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = AutonomousStrategyReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "Autonomous Strategy Report" in content

    def test_export_html(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = AutonomousStrategyReporter(output_dir=tmpdir)
            path = reporter.export_html(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "<!DOCTYPE html>" in content
