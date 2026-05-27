"""tests/unit/test_infrastructure_brain.py — tests for infrastructure/brain package"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from infrastructure.brain.schemas import (
    AIAwareBalancing,
    AutonomousTopologyAdaptation,
    GlobalWorkloadCognition,
    InfrastructureBrainReport,
    InfrastructureCognition,
    InfrastructureRiskForecast,
    PredictiveCapacityForecast,
    RegionalResilienceOrchestration,
)
from infrastructure.brain.infrastructure_cognition import InfrastructureCognitionAnalyzer
from infrastructure.brain.capacity_forecaster import PredictiveCapacityForecaster
from infrastructure.brain.workload_cognition import GlobalWorkloadCognitionAnalyzer
from infrastructure.brain.ai_balancer import AIAwareInfrastructureBalancer
from infrastructure.brain.topology_adapter import AutonomousTopologyAdapter
from infrastructure.brain.resilience_orchestrator import RegionalResilienceOrchestrator
from infrastructure.brain.risk_forecaster import InfrastructureRiskForecaster
from infrastructure.brain.engine import InfrastructureBrainEngine
from infrastructure.brain.reporter import InfrastructureBrainReporter


# ---------------------------------------------------------------------------
# Schema default tests (8)
# ---------------------------------------------------------------------------

class TestInfrastructureCognitionDefaults:
    def test_default_id_is_set(self):
        obj = InfrastructureCognition()
        assert obj.id and len(obj.id) > 0

    def test_default_timestamp_is_set(self):
        obj = InfrastructureCognition()
        assert obj.timestamp is not None

    def test_defaults_are_zero_or_empty(self):
        obj = InfrastructureCognition()
        assert obj.cpu_utilization_percent == 0.0
        assert obj.memory_utilization_percent == 0.0
        assert obj.active_nodes == 0
        assert obj.anomalies_detected == []


class TestPredictiveCapacityForecastDefaults:
    def test_default_id_is_set(self):
        obj = PredictiveCapacityForecast()
        assert obj.id and len(obj.id) > 0

    def test_default_horizon_is_24(self):
        obj = PredictiveCapacityForecast()
        assert obj.forecast_horizon_hours == 24


class TestGlobalWorkloadCognitionDefaults:
    def test_default_id_is_set(self):
        obj = GlobalWorkloadCognition()
        assert obj.id and len(obj.id) > 0

    def test_default_dicts_are_empty(self):
        obj = GlobalWorkloadCognition()
        assert obj.region_distribution == {}
        assert obj.workload_types == {}


class TestAIAwareBalancingDefaults:
    def test_default_id_is_set(self):
        obj = AIAwareBalancing()
        assert obj.id and len(obj.id) > 0

    def test_default_strategy(self):
        obj = AIAwareBalancing()
        assert obj.balancing_strategy == "round-robin"


class TestAutonomousTopologyAdaptationDefaults:
    def test_default_id_is_set(self):
        obj = AutonomousTopologyAdaptation()
        assert obj.id and len(obj.id) > 0

    def test_default_nodes_are_zero(self):
        obj = AutonomousTopologyAdaptation()
        assert obj.nodes_to_add == 0
        assert obj.nodes_to_remove == 0


class TestRegionalResilienceOrchestrationDefaults:
    def test_default_id_is_set(self):
        obj = RegionalResilienceOrchestration()
        assert obj.id and len(obj.id) > 0

    def test_default_redundancy(self):
        obj = RegionalResilienceOrchestration()
        assert obj.redundancy_level == "none"


class TestInfrastructureRiskForecastDefaults:
    def test_default_id_is_set(self):
        obj = InfrastructureRiskForecast()
        assert obj.id and len(obj.id) > 0

    def test_default_risk_level(self):
        obj = InfrastructureRiskForecast()
        assert obj.overall_risk_level == "low"


class TestInfrastructureBrainReportDefaults:
    def test_default_id_is_set(self):
        obj = InfrastructureBrainReport()
        assert obj.id and len(obj.id) > 0

    def test_default_report_id_empty(self):
        obj = InfrastructureBrainReport()
        assert obj.report_id == ""

    def test_default_components_are_none(self):
        obj = InfrastructureBrainReport()
        assert obj.cognition is None
        assert obj.capacity_forecast is None
        assert obj.workload_cognition is None
        assert obj.ai_balancing is None
        assert obj.topology_adaptation is None
        assert obj.resilience_orchestration is None
        assert obj.risk_forecast is None


# ---------------------------------------------------------------------------
# Component tests — InfrastructureCognitionAnalyzer
# ---------------------------------------------------------------------------

class TestInfrastructureCognitionAnalyzer:
    def test_cognize_healthy_cluster(self):
        analyzer = InfrastructureCognitionAnalyzer()
        data = {
            "nodes": [
                {"status": "healthy"},
                {"status": "healthy"},
                {"status": "healthy"},
            ],
            "cpu_utilization_percent": 40.0,
            "memory_utilization_percent": 50.0,
            "disk_utilization_percent": 30.0,
            "network_throughput_mbps": 100.0,
        }
        result = analyzer.cognize(data)
        assert result["overall_health_score"] == 100.0
        assert result["active_nodes"] == 3
        assert result["failed_nodes"] == 0
        assert result["anomalies_detected"] == []

    def test_cognize_with_failed_nodes(self):
        analyzer = InfrastructureCognitionAnalyzer()
        data = {
            "nodes": [
                {"status": "healthy"},
                {"status": "failed"},
                {"status": "degraded"},
            ],
            "cpu_utilization_percent": 95.0,
            "memory_utilization_percent": 50.0,
            "disk_utilization_percent": 30.0,
            "network_throughput_mbps": 100.0,
        }
        result = analyzer.cognize(data)
        assert result["failed_nodes"] == 1
        assert result["degraded_nodes"] == 1
        assert len(result["anomalies_detected"]) >= 2

    def test_to_schema_returns_correct_type(self):
        analyzer = InfrastructureCognitionAnalyzer()
        result = analyzer.cognize({"nodes": [], "cpu_utilization_percent": 10.0})
        schema = analyzer.to_schema(result)
        assert isinstance(schema, InfrastructureCognition)
        assert schema.cpu_utilization_percent == 10.0


# ---------------------------------------------------------------------------
# Component tests — PredictiveCapacityForecaster
# ---------------------------------------------------------------------------

class TestPredictiveCapacityForecaster:
    def test_forecast_predicts_increase(self):
        forecaster = PredictiveCapacityForecaster()
        data = {
            "current_cpu": 60.0,
            "current_memory_gb": 32.0,
            "current_storage_gb": 500.0,
            "current_network_mbps": 1000.0,
            "forecast_horizon_hours": 48,
            "current_cost_per_hour": 10.0,
        }
        result = forecaster.forecast(data)
        assert result["predicted_cpu_demand"] > 60.0
        assert result["forecast_horizon_hours"] == 48
        assert result["predicted_cost_per_hour"] > 10.0

    def test_to_schema_returns_correct_type(self):
        forecaster = PredictiveCapacityForecaster()
        result = forecaster.forecast({"current_cpu": 50.0})
        schema = forecaster.to_schema(result)
        assert isinstance(schema, PredictiveCapacityForecast)


# ---------------------------------------------------------------------------
# Component tests — GlobalWorkloadCognitionAnalyzer
# ---------------------------------------------------------------------------

class TestGlobalWorkloadCognitionAnalyzer:
    def test_analyze_with_regions(self):
        analyzer = GlobalWorkloadCognitionAnalyzer()
        data = {
            "regions": {"us-east": 50, "eu-west": 30, "ap-south": 120},
            "workload_types": {"web": 100, "batch": 50, "ai": 50},
            "average_latency_ms": 80.0,
            "throughput_requests_per_sec": 8000.0,
            "idle_capacity_percent": 25.0,
        }
        result = analyzer.analyze(data)
        assert result["total_workloads"] == 200
        assert result["active_regions"] == 3
        assert "ap-south" in result["bottleneck_regions"]

    def test_to_schema_returns_correct_type(self):
        analyzer = GlobalWorkloadCognitionAnalyzer()
        result = analyzer.analyze({"regions": {}, "workload_types": {}})
        schema = analyzer.to_schema(result)
        assert isinstance(schema, GlobalWorkloadCognition)


# ---------------------------------------------------------------------------
# Component tests — AIAwareInfrastructureBalancer
# ---------------------------------------------------------------------------

class TestAIAwareInfrastructureBalancer:
    def test_balance_with_load_shift(self):
        balancer = AIAwareInfrastructureBalancer()
        data = {
            "current_load_distribution": {"us-east": 70.0, "eu-west": 30.0},
            "target_load_distribution": {"us-east": 50.0, "eu-west": 50.0},
            "gpu_allocation_percent": 60.0,
            "balancing_strategy": "ai-weighted",
        }
        result = balancer.balance(data)
        assert len(result["rebalance_actions"]) > 0
        assert result["traffic_shift_percent"] > 0

    def test_to_schema_returns_correct_type(self):
        balancer = AIAwareInfrastructureBalancer()
        result = balancer.balance({})
        schema = balancer.to_schema(result)
        assert isinstance(schema, AIAwareBalancing)


# ---------------------------------------------------------------------------
# Component tests — AutonomousTopologyAdapter
# ---------------------------------------------------------------------------

class TestAutonomousTopologyAdapter:
    def test_adapt_with_triggers(self):
        adapter = AutonomousTopologyAdapter()
        data = {
            "current_topology": {"nodes": 5, "connections": 10},
            "triggers": ["load_imbalance", "latency_spike"],
            "topology_health_before": 85.0,
        }
        result = adapter.adapt(data)
        assert result["nodes_to_add"] == 1
        assert result["connections_to_reroute"] >= 2
        assert result["topology_health_after"] > result["topology_health_before"]

    def test_to_schema_returns_correct_type(self):
        adapter = AutonomousTopologyAdapter()
        result = adapter.adapt({})
        schema = adapter.to_schema(result)
        assert isinstance(schema, AutonomousTopologyAdaptation)


# ---------------------------------------------------------------------------
# Component tests — RegionalResilienceOrchestrator
# ---------------------------------------------------------------------------

class TestRegionalResilienceOrchestrator:
    def test_orchestrate_active_standby(self):
        orchestrator = RegionalResilienceOrchestrator()
        data = {
            "regions": {"us-east": "active", "eu-west": "standby"},
            "disaster_recovery_rpo_seconds": 300.0,
            "disaster_recovery_rto_seconds": 600.0,
            "redundancy_level": "active-standby",
        }
        result = orchestrator.orchestrate(data)
        assert result["region_states"]["us-east"] == "active"
        assert result["region_states"]["eu-west"] == "standby"
        assert result["failover_readiness_percent"] > 0

    def test_to_schema_returns_correct_type(self):
        orchestrator = RegionalResilienceOrchestrator()
        result = orchestrator.orchestrate({"regions": {}})
        schema = orchestrator.to_schema(result)
        assert isinstance(schema, RegionalResilienceOrchestration)


# ---------------------------------------------------------------------------
# Component tests — InfrastructureRiskForecaster
# ---------------------------------------------------------------------------

class TestInfrastructureRiskForecaster:
    def test_forecast_with_vulnerabilities(self):
        forecaster = InfrastructureRiskForecaster()
        data = {
            "risk_categories": {"hardware": "high", "network": "low"},
            "high_risk_assets": ["node-1", "switch-3"],
            "vulnerability_count": 5,
            "patch_compliance_percent": 80.0,
            "mean_time_between_failures_hours": 500.0,
        }
        result = forecaster.forecast(data)
        assert result["overall_risk_level"] == "high"
        assert len(result["mitigation_actions"]) > 0

    def test_forecast_low_risk(self):
        forecaster = InfrastructureRiskForecaster()
        data = {
            "risk_categories": {"hardware": "low"},
            "high_risk_assets": [],
            "vulnerability_count": 0,
            "patch_compliance_percent": 100.0,
        }
        result = forecaster.forecast(data)
        assert result["overall_risk_level"] == "low"

    def test_to_schema_returns_correct_type(self):
        forecaster = InfrastructureRiskForecaster()
        result = forecaster.forecast({})
        schema = forecaster.to_schema(result)
        assert isinstance(schema, InfrastructureRiskForecast)


# ---------------------------------------------------------------------------
# Engine tests — InfrastructureBrainEngine
# ---------------------------------------------------------------------------

class TestInfrastructureBrainEngine:
    def teardown_method(self):
        InfrastructureBrainEngine.reset_instance()

    def test_engine_is_singleton(self):
        e1 = InfrastructureBrainEngine.get_instance()
        e2 = InfrastructureBrainEngine.get_instance()
        assert e1 is e2

    def test_reset_instance_creates_new(self):
        e1 = InfrastructureBrainEngine.get_instance()
        InfrastructureBrainEngine.reset_instance()
        e2 = InfrastructureBrainEngine.get_instance()
        assert e1 is not e2

    def test_assess_returns_report(self):
        engine = InfrastructureBrainEngine.get_instance()
        data = {
            "cognition_data": {
                "nodes": [{"status": "healthy"}],
                "cpu_utilization_percent": 30.0,
            },
            "capacity_data": {"current_cpu": 50.0},
            "workload_data": {"regions": {"us-east": 10}},
            "balancer_data": {},
            "topology_data": {},
            "resilience_data": {"regions": {"us-east": "active"}},
            "risk_data": {},
        }
        report = engine.assess(data)
        assert isinstance(report, InfrastructureBrainReport)
        assert report.report_id.startswith("IB-")
        assert report.cognition is not None
        assert report.capacity_forecast is not None
        assert report.workload_cognition is not None
        assert report.ai_balancing is not None
        assert report.topology_adaptation is not None
        assert report.resilience_orchestration is not None
        assert report.risk_forecast is not None
        assert report.overall_score >= 0.0

    def test_assess_empty_data(self):
        engine = InfrastructureBrainEngine.get_instance()
        report = engine.assess({})
        assert isinstance(report, InfrastructureBrainReport)
        assert report.cognition is not None
        assert report.report_id.startswith("IB-")

    def test_assess_none_data(self):
        engine = InfrastructureBrainEngine.get_instance()
        report = engine.assess(None)
        assert isinstance(report, InfrastructureBrainReport)
        assert report.cognition is not None


# ---------------------------------------------------------------------------
# Reporter tests — InfrastructureBrainReporter
# ---------------------------------------------------------------------------

class TestInfrastructureBrainReporter:
    @pytest.fixture
    def report(self):
        engine = InfrastructureBrainEngine.get_instance()
        return engine.assess({
            "cognition_data": {
                "nodes": [{"status": "healthy"}, {"status": "healthy"}],
                "cpu_utilization_percent": 30.0,
            },
            "capacity_data": {"current_cpu": 50.0},
            "workload_data": {"regions": {"us-east": 20}},
            "balancer_data": {},
            "topology_data": {},
            "resilience_data": {"regions": {"us-east": "active"}},
            "risk_data": {},
        })

    def teardown_method(self):
        InfrastructureBrainEngine.reset_instance()

    def test_export_json(self, report):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = InfrastructureBrainReporter(output_dir=tmpdir)
            filepath = reporter.export_json(report)
            assert os.path.exists(filepath)
            assert filepath.endswith(".json")
            with open(filepath, "r") as f:
                data = json.load(f)
            assert data["report_id"] == report.report_id

    def test_export_markdown(self, report):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = InfrastructureBrainReporter(output_dir=tmpdir)
            filepath = reporter.export_markdown(report)
            assert os.path.exists(filepath)
            assert filepath.endswith(".md")
            with open(filepath, "r") as f:
                content = f.read()
            assert "Infrastructure Brain Report" in content
            assert report.report_id in content

    def test_export_html(self, report):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = InfrastructureBrainReporter(output_dir=tmpdir)
            filepath = reporter.export_html(report)
            assert os.path.exists(filepath)
            assert filepath.endswith(".html")
            with open(filepath, "r") as f:
                content = f.read()
            assert "<!DOCTYPE html>" in content
            assert report.report_id in content

    def test_export_grafana_json(self, report):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = InfrastructureBrainReporter(output_dir=tmpdir)
            filepath = reporter.export_grafana_json(report)
            assert os.path.exists(filepath)
            assert filepath.endswith("_grafana.json")
            with open(filepath, "r") as f:
                data = json.load(f)
            assert "dashboard" in data
            assert "title" in data["dashboard"]
            assert "panels" in data["dashboard"]

    def test_exports_from_critical_report(self):
        engine = InfrastructureBrainEngine.get_instance()
        InfrastructureBrainEngine.reset_instance()
        report = engine.assess({
            "cognition_data": {
                "nodes": [{"status": "failed"}, {"status": "healthy"}],
                "cpu_utilization_percent": 95.0,
            },
            "capacity_data": {"current_cpu": 90.0},
            "workload_data": {"regions": {"us-east": 150}},
            "balancer_data": {},
            "topology_data": {},
            "resilience_data": {"regions": {"us-east": "active"}},
            "risk_data": {"risk_categories": {"hardware": "critical"}},
        })
        assert len(report.critical_alerts) > 0

        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = InfrastructureBrainReporter(output_dir=tmpdir)
            json_path = reporter.export_json(report)
            assert os.path.exists(json_path)

            md_path = reporter.export_markdown(report)
            with open(md_path, "r") as f:
                content = f.read()
            assert "**Report ID:**" in content

            html_path = reporter.export_html(report)
            assert os.path.exists(html_path)

            grafana_path = reporter.export_grafana_json(report)
            assert os.path.exists(grafana_path)
