from __future__ import annotations

import hashlib
import json
import os
import tempfile
import threading
import uuid
from datetime import datetime

import pytest

from economics.supply_chain.schemas import (
    PREFIX,
    CostDynamicOptimization,
    EconomicShockSimulation,
    GlobalInventoryLinkage,
    LogisticsResilienceMetric,
    ProcurementStrategy,
    SupplierBehaviorPrediction,
    SupplyChainReport,
    SupplyChainRiskAssessment,
)
from economics.supply_chain.risk_assessment import SupplyChainRiskAssessor
from economics.supply_chain.cost_optimizer import CostDynamicOptimizer
from economics.supply_chain.supplier_predictor import SupplierBehaviorPredictor
from economics.supply_chain.inventory_linkage import GlobalInventoryLinkageAnalyzer
from economics.supply_chain.shock_simulator import EconomicShockSimulator
from economics.supply_chain.procurement_strategy import ProcurementStrategyOptimizer
from economics.supply_chain.logistics_resilience import LogisticsResilienceAnalyzer
from economics.supply_chain.engine import SupplyChainCognitionEngine
from economics.supply_chain.reporter import SupplyChainReporter


# ---------------------------------------------------------------------------
# Schema Default Tests
# ---------------------------------------------------------------------------

class TestRiskAssessmentDefaults:
    def test_default_values(self):
        s = SupplyChainRiskAssessment()
        assert s.assessment_id.startswith("ESC-SR-")
        assert s.risk_category == ""
        assert s.risk_score == 0.0
        assert s.affected_suppliers == []
        assert s.mitigation_strategies == []
        assert s.risk_hash == ""

    def test_id_format(self):
        s = SupplyChainRiskAssessment()
        parts = s.assessment_id.split("-")
        assert parts[0] == "ESC"
        assert parts[1] == "SR"


class TestCostDynamicOptimizationDefaults:
    def test_default_values(self):
        s = CostDynamicOptimization()
        assert s.optimization_id.startswith("ESC-CO-")
        assert s.cost_category == ""
        assert s.cost_before == 0.0
        assert s.cost_after == 0.0
        assert s.savings_percentage == 0.0
        assert s.optimization_hash == ""

    def test_id_format(self):
        s = CostDynamicOptimization()
        parts = s.optimization_id.split("-")
        assert parts[0] == "ESC"
        assert parts[1] == "CO"


class TestSupplierBehaviorPredictionDefaults:
    def test_default_values(self):
        s = SupplierBehaviorPrediction()
        assert s.prediction_id.startswith("ESC-SB-")
        assert s.supplier_id == ""
        assert s.predicted_reliability == 0.0
        assert s.predicted_delivery_time == 0.0
        assert s.behavior_confidence == 0.0
        assert s.prediction_hash == ""

    def test_id_format(self):
        s = SupplierBehaviorPrediction()
        parts = s.prediction_id.split("-")
        assert parts[0] == "ESC"


class TestGlobalInventoryLinkageDefaults:
    def test_default_values(self):
        s = GlobalInventoryLinkage()
        assert s.linkage_id.startswith("ESC-GI-")
        assert s.linked_warehouses == []
        assert s.inventory_sync_score == 0.0
        assert s.stockout_risk == 0.0
        assert s.linkage_hash == ""

    def test_id_format(self):
        s = GlobalInventoryLinkage()
        assert "ESC-GI-" in s.linkage_id


class TestEconomicShockSimulationDefaults:
    def test_default_values(self):
        s = EconomicShockSimulation()
        assert s.simulation_id.startswith("ESC-ES-")
        assert s.shock_type == ""
        assert s.shock_magnitude == 0.0
        assert s.impacted_nodes == []
        assert s.recovery_time_estimate == 0.0
        assert s.simulation_hash == ""

    def test_id_format(self):
        s = EconomicShockSimulation()
        assert "ESC-ES-" in s.simulation_id


class TestProcurementStrategyDefaults:
    def test_default_values(self):
        s = ProcurementStrategy()
        assert s.strategy_id.startswith("ESC-PS-")
        assert s.strategy_name == ""
        assert s.cost_efficiency == 0.0
        assert s.supplier_diversification == 0.0
        assert s.lead_time_reduction == 0.0
        assert s.strategy_hash == ""


class TestLogisticsResilienceMetricDefaults:
    def test_default_values(self):
        s = LogisticsResilienceMetric()
        assert s.metric_id.startswith("ESC-LR-")
        assert s.transport_mode == ""
        assert s.resilience_score == 0.0
        assert s.disruption_recovery_hours == 0.0
        assert s.alternative_routes == 0
        assert s.logistics_hash == ""


class TestSupplyChainReportDefaults:
    def test_default_values(self):
        s = SupplyChainReport()
        assert s.report_id.startswith("ESC-")
        assert isinstance(s.generated_at, datetime)
        assert s.risk_assessment is None
        assert s.cost_optimization is None
        assert s.supplier_prediction is None
        assert s.inventory_linkage is None
        assert s.shock_simulation is None
        assert s.procurement_strategy is None
        assert s.logistics_resilience is None
        assert s.overall_supply_chain_score == 0.0
        assert s.summary == ""


# ---------------------------------------------------------------------------
# Schema Custom Values Tests
# ---------------------------------------------------------------------------

class TestSchemaCustomValues:
    def test_risk_assessment_custom(self):
        s = SupplyChainRiskAssessment(
            risk_category="geopolitical",
            risk_score=0.75,
            affected_suppliers=["SUP-001", "SUP-002"],
            mitigation_strategies=["diversify", "stockpile"],
            risk_hash="abc123",
        )
        assert s.risk_category == "geopolitical"
        assert s.risk_score == 0.75
        assert len(s.affected_suppliers) == 2
        assert "diversify" in s.mitigation_strategies
        assert s.risk_hash == "abc123"

    def test_cost_optimization_custom(self):
        s = CostDynamicOptimization(
            cost_category="logistics",
            cost_before=5000.0,
            cost_after=3500.0,
            savings_percentage=0.3,
        )
        assert s.cost_category == "logistics"
        assert s.cost_before == 5000.0
        assert s.cost_after == 3500.0
        assert s.savings_percentage == 0.3

    def test_clamping(self):
        assessor = SupplyChainRiskAssessor()
        r1 = assessor.run({"risk_score": 1.5})
        assert r1["risk_score"] == 1.0
        r2 = assessor.run({"risk_score": -0.5})
        assert r2["risk_score"] == 0.0
        optimizer = CostDynamicOptimizer()
        r3 = optimizer.run({"cost_before": 0, "cost_after": 100})
        assert r3["savings_percentage"] == 0.0


# ---------------------------------------------------------------------------
# Component run(None) Tests
# ---------------------------------------------------------------------------

class TestComponentRunNone:
    def test_risk_assessor_none(self):
        a = SupplyChainRiskAssessor()
        r = a.run(None)
        assert r["risk_category"] == "general"
        assert r["risk_score"] == 0.5
        assert r["affected_suppliers"] == []
        assert r["mitigation_strategies"] == []
        assert len(r["risk_hash"]) == 64

    def test_cost_optimizer_none(self):
        a = CostDynamicOptimizer()
        r = a.run(None)
        assert r["cost_category"] == "operational"
        assert r["cost_before"] == 1000.0
        assert r["cost_after"] == 800.0
        assert r["savings_percentage"] == 0.2
        assert len(r["optimization_hash"]) == 64

    def test_supplier_predictor_none(self):
        a = SupplierBehaviorPredictor()
        r = a.run(None)
        assert r["supplier_id"] == "SUP-001"
        assert r["predicted_reliability"] == 0.85
        assert r["predicted_delivery_time"] == 7.0
        assert r["behavior_confidence"] == 0.75
        assert len(r["prediction_hash"]) == 64

    def test_inventory_linkage_none(self):
        a = GlobalInventoryLinkageAnalyzer()
        r = a.run(None)
        assert r["linked_warehouses"] == ["WH-DEFAULT"]
        assert r["inventory_sync_score"] == 0.8
        assert r["stockout_risk"] == 0.15
        assert len(r["linkage_hash"]) == 64

    def test_shock_simulator_none(self):
        a = EconomicShockSimulator()
        r = a.run(None)
        assert r["shock_type"] == "demand_shift"
        assert r["shock_magnitude"] == 0.3
        assert r["recovery_time_estimate"] == 30.0
        assert len(r["simulation_hash"]) == 64

    def test_procurement_strategy_none(self):
        a = ProcurementStrategyOptimizer()
        r = a.run(None)
        assert r["strategy_name"] == "balanced"
        assert r["cost_efficiency"] == 0.7
        assert r["supplier_diversification"] == 0.6
        assert r["lead_time_reduction"] == 0.5
        assert len(r["strategy_hash"]) == 64

    def test_logistics_resilience_none(self):
        a = LogisticsResilienceAnalyzer()
        r = a.run(None)
        assert r["transport_mode"] == "road"
        assert r["resilience_score"] == 0.65
        assert r["disruption_recovery_hours"] == 24.0
        assert r["alternative_routes"] == 3
        assert len(r["logistics_hash"]) == 64


# ---------------------------------------------------------------------------
# Component run(custom_data) Tests
# ---------------------------------------------------------------------------

class TestComponentRunCustom:
    def test_risk_assessor_custom(self):
        a = SupplyChainRiskAssessor()
        r = a.run({"risk_category": "cyber", "risk_score": 0.9, "affected_suppliers": ["S1", "S2"], "mitigation_strategies": ["backup"]})
        assert r["risk_category"] == "cyber"
        assert r["risk_score"] == 0.9
        assert r["affected_suppliers"] == ["S1", "S2"]
        assert len(r["risk_hash"]) == 64

    def test_cost_optimizer_custom(self):
        a = CostDynamicOptimizer()
        r = a.run({"cost_category": "procurement", "cost_before": 2000.0, "cost_after": 1000.0})
        assert r["cost_category"] == "procurement"
        assert r["cost_before"] == 2000.0
        assert r["cost_after"] == 1000.0
        assert r["savings_percentage"] == 0.5

    def test_supplier_predictor_custom(self):
        a = SupplierBehaviorPredictor()
        r = a.run({"supplier_id": "SUP-X", "predicted_reliability": 0.92, "predicted_delivery_time": 3.0, "behavior_confidence": 0.88})
        assert r["supplier_id"] == "SUP-X"
        assert r["predicted_reliability"] == 0.92
        assert r["predicted_delivery_time"] == 3.0

    def test_inventory_linkage_custom(self):
        a = GlobalInventoryLinkageAnalyzer()
        r = a.run({"linked_warehouses": ["WH-A", "WH-B"], "inventory_sync_score": 0.9, "stockout_risk": 0.05})
        assert r["linked_warehouses"] == ["WH-A", "WH-B"]
        assert r["inventory_sync_score"] == 0.9
        assert r["stockout_risk"] == 0.05

    def test_shock_simulator_custom(self):
        a = EconomicShockSimulator()
        r = a.run({"shock_type": "supply_disruption", "shock_magnitude": 0.6, "impacted_nodes": ["N-A", "N-B"]})
        assert r["shock_type"] == "supply_disruption"
        assert r["shock_magnitude"] == 0.6
        assert r["recovery_time_estimate"] == 60.0

    def test_procurement_custom(self):
        a = ProcurementStrategyOptimizer()
        r = a.run({"strategy_name": "aggressive", "cost_efficiency": 0.9, "supplier_diversification": 0.8, "lead_time_reduction": 0.7})
        assert r["strategy_name"] == "aggressive"
        assert r["cost_efficiency"] == 0.9
        assert r["supplier_diversification"] == 0.8

    def test_logistics_custom(self):
        a = LogisticsResilienceAnalyzer()
        r = a.run({"transport_mode": "air", "resilience_score": 0.85, "disruption_recovery_hours": 12.0, "alternative_routes": 5})
        assert r["transport_mode"] == "air"
        assert r["resilience_score"] == 0.85
        assert r["alternative_routes"] == 5


# ---------------------------------------------------------------------------
# Component to_schema() Tests
# ---------------------------------------------------------------------------

class TestComponentToSchema:
    def test_risk_to_schema(self):
        a = SupplyChainRiskAssessor()
        r = a.run({"risk_category": "test", "risk_score": 0.5})
        s = a.to_schema(r)
        assert isinstance(s, SupplyChainRiskAssessment)
        assert s.risk_category == "test"
        assert s.risk_score == 0.5

    def test_cost_to_schema(self):
        a = CostDynamicOptimizer()
        r = a.run({"cost_before": 100.0, "cost_after": 80.0})
        s = a.to_schema(r)
        assert isinstance(s, CostDynamicOptimization)
        assert s.savings_percentage == 0.2

    def test_supplier_to_schema(self):
        a = SupplierBehaviorPredictor()
        r = a.run({"supplier_id": "S-99"})
        s = a.to_schema(r)
        assert isinstance(s, SupplierBehaviorPrediction)
        assert s.supplier_id == "S-99"

    def test_inventory_to_schema(self):
        a = GlobalInventoryLinkageAnalyzer()
        r = a.run({"stockout_risk": 0.25})
        s = a.to_schema(r)
        assert isinstance(s, GlobalInventoryLinkage)
        assert s.stockout_risk == 0.25

    def test_shock_to_schema(self):
        a = EconomicShockSimulator()
        r = a.run({"shock_magnitude": 0.45})
        s = a.to_schema(r)
        assert isinstance(s, EconomicShockSimulation)
        assert s.recovery_time_estimate == 45.0

    def test_procurement_to_schema(self):
        a = ProcurementStrategyOptimizer()
        r = a.run({"strategy_name": "safe"})
        s = a.to_schema(r)
        assert isinstance(s, ProcurementStrategy)
        assert s.strategy_name == "safe"

    def test_logistics_to_schema(self):
        a = LogisticsResilienceAnalyzer()
        r = a.run({"transport_mode": "sea"})
        s = a.to_schema(r)
        assert isinstance(s, LogisticsResilienceMetric)
        assert s.transport_mode == "sea"


# ---------------------------------------------------------------------------
# Engine Tests
# ---------------------------------------------------------------------------

class TestEngineSingleton:
    def test_get_instance(self):
        SupplyChainCognitionEngine.reset_instance()
        e1 = SupplyChainCognitionEngine.get_instance()
        e2 = SupplyChainCognitionEngine.get_instance()
        assert e1 is e2

    def test_reset(self):
        SupplyChainCognitionEngine.reset_instance()
        e1 = SupplyChainCognitionEngine.get_instance()
        SupplyChainCognitionEngine.reset_instance()
        e2 = SupplyChainCognitionEngine.get_instance()
        assert e1 is not e2

    def test_thread_safety(self):
        SupplyChainCognitionEngine.reset_instance()
        instances = []

        def get_instance():
            instances.append(SupplyChainCognitionEngine.get_instance())

        threads = [threading.Thread(target=get_instance) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        first = instances[0]
        for inst in instances[1:]:
            assert inst is first

    def test_empty_assess(self):
        SupplyChainCognitionEngine.reset_instance()
        engine = SupplyChainCognitionEngine.get_instance()
        report = engine.assess(None)
        assert isinstance(report, SupplyChainReport)
        assert report.risk_assessment is not None
        assert report.cost_optimization is not None
        assert report.supplier_prediction is not None
        assert report.inventory_linkage is not None
        assert report.shock_simulation is not None
        assert report.procurement_strategy is not None
        assert report.logistics_resilience is not None
        assert 0.0 <= report.overall_supply_chain_score <= 1.0

    def test_full_assess(self):
        SupplyChainCognitionEngine.reset_instance()
        engine = SupplyChainCognitionEngine.get_instance()
        data = {
            "risk": {"risk_category": "weather", "risk_score": 0.2, "affected_suppliers": ["S1"], "mitigation_strategies": ["reroute"]},
            "cost": {"cost_category": "transport", "cost_before": 5000.0, "cost_after": 3000.0},
            "supplier": {"supplier_id": "SUP-100", "predicted_reliability": 0.95, "predicted_delivery_time": 2.0, "behavior_confidence": 0.9},
            "inventory": {"linked_warehouses": ["WH-1", "WH-2"], "inventory_sync_score": 0.9, "stockout_risk": 0.05},
            "shock": {"shock_type": "natural_disaster", "shock_magnitude": 0.1, "impacted_nodes": ["N-1"]},
            "procurement": {"strategy_name": "cost_leader", "cost_efficiency": 0.9, "supplier_diversification": 0.7, "lead_time_reduction": 0.6},
            "logistics": {"transport_mode": "rail", "resilience_score": 0.8, "disruption_recovery_hours": 10.0, "alternative_routes": 4},
        }
        report = engine.assess(data)
        assert report.risk_assessment.risk_category == "weather"
        assert report.cost_optimization.cost_before == 5000.0
        assert report.supplier_prediction.predicted_reliability == 0.95
        assert report.inventory_linkage.inventory_sync_score == 0.9
        assert report.shock_simulation.shock_magnitude == 0.1
        assert report.procurement_strategy.strategy_name == "cost_leader"
        assert report.logistics_resilience.transport_mode == "rail"

    def test_report_id_format(self):
        SupplyChainCognitionEngine.reset_instance()
        engine = SupplyChainCognitionEngine.get_instance()
        report = engine.assess(None)
        assert report.report_id.startswith("ESC-")
        parts = report.report_id.split("-")
        assert parts[0] == "ESC"

    def test_determinism(self):
        SupplyChainCognitionEngine.reset_instance()
        engine = SupplyChainCognitionEngine.get_instance()
        data = {
            "risk": {"risk_category": "fixed", "risk_score": 0.3},
            "cost": {"cost_before": 1000.0, "cost_after": 700.0},
            "supplier": {"supplier_id": "S-FIXED", "predicted_reliability": 0.9},
            "inventory": {"inventory_sync_score": 0.85},
            "shock": {"shock_magnitude": 0.2},
            "procurement": {"cost_efficiency": 0.8},
            "logistics": {"resilience_score": 0.75},
        }
        report1 = engine.assess(data)
        report2 = engine.assess(data)
        # Scores should be deterministic (no UUID in score calc)
        assert report1.overall_supply_chain_score == report2.overall_supply_chain_score
        # Hashes should be deterministic (based on data content only)
        assert report1.risk_assessment.risk_hash == report2.risk_assessment.risk_hash
        assert report1.cost_optimization.optimization_hash == report2.cost_optimization.optimization_hash
        assert report1.supplier_prediction.prediction_hash == report2.supplier_prediction.prediction_hash
        assert report1.inventory_linkage.linkage_hash == report2.inventory_linkage.linkage_hash
        assert report1.shock_simulation.simulation_hash == report2.shock_simulation.simulation_hash
        assert report1.procurement_strategy.strategy_hash == report2.procurement_strategy.strategy_hash
        assert report1.logistics_resilience.logistics_hash == report2.logistics_resilience.logistics_hash


# ---------------------------------------------------------------------------
# Reporter Tests
# ---------------------------------------------------------------------------

class TestReporter:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.tmpdir = tempfile.mkdtemp()
        self.reporter = SupplyChainReporter(self.tmpdir)
        SupplyChainCognitionEngine.reset_instance()
        engine = SupplyChainCognitionEngine.get_instance()
        self.report = engine.assess(None)
        yield
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_export_json(self):
        path = self.reporter.export_json(self.report)
        assert os.path.exists(path)
        with open(path, "r") as f:
            data = json.load(f)
        assert "report_id" in data
        assert "overall_supply_chain_score" in data

    def test_export_markdown(self):
        path = self.reporter.export_markdown(self.report)
        assert os.path.exists(path)
        with open(path, "r") as f:
            content = f.read()
        assert "Supply Chain Cognition Report" in content
        assert "Risk Assessment" in content
        assert "Cost Optimization" in content

    def test_export_html(self):
        path = self.reporter.export_html(self.report)
        assert os.path.exists(path)
        with open(path, "r") as f:
            content = f.read()
        assert "<!DOCTYPE html>" in content
        assert "Supply Chain Cognition Report" in content
        assert "Overall Score" in content

    def test_export_grafana(self):
        path = self.reporter.export_grafana(self.report)
        assert os.path.exists(path)
        with open(path, "r") as f:
            data = json.load(f)
        assert "dashboard" in data
        assert "title" in data["dashboard"]

    def test_grafana_dashboard_title(self):
        path = self.reporter.export_grafana(self.report)
        with open(path, "r") as f:
            data = json.load(f)
        assert data["dashboard"]["title"] == "Supply Chain Cognition Dashboard"

    def test_grafana_panels(self):
        path = self.reporter.export_grafana(self.report)
        with open(path, "r") as f:
            data = json.load(f)
        panels = data["dashboard"]["panels"]
        assert len(panels) == 8
        titles = [p["title"] for p in panels]
        assert "Overall Supply Chain Score" in titles
        assert "Risk Score" in titles
        assert "Savings Percentage" in titles

    def test_grafana_values_range(self):
        path = self.reporter.export_grafana(self.report)
        with open(path, "r") as f:
            data = json.load(f)
        for panel in data["dashboard"]["panels"]:
            assert 0 <= panel["value"] <= 100
            assert panel["max"] == 100


# ---------------------------------------------------------------------------
# Additional Tests
# ---------------------------------------------------------------------------

class TestSHA256Hashing:
    def test_risk_hash_is_sha256(self):
        a = SupplyChainRiskAssessor()
        r = a.run({"risk_category": "test", "risk_score": 0.5})
        raw = "test|0.5||"
        expected = hashlib.sha256(raw.encode()).hexdigest()
        assert r["risk_hash"] == expected

    def test_cost_hash_is_sha256(self):
        a = CostDynamicOptimizer()
        r = a.run({"cost_before": 100.0, "cost_after": 80.0})
        raw = "operational|100.0|80.0|0.2"
        expected = hashlib.sha256(raw.encode()).hexdigest()
        assert r["optimization_hash"] == expected

    def test_hash_changes_with_data(self):
        a = SupplyChainRiskAssessor()
        r1 = a.run({"risk_score": 0.3})
        r2 = a.run({"risk_score": 0.7})
        assert r1["risk_hash"] != r2["risk_hash"]


class TestPrefix:
    def test_prefix_value(self):
        assert PREFIX == "ESC"

    def test_all_ids_have_prefix(self):
        a = SupplyChainRiskAssessor()
        r = a.run(None)
        assert r["assessment_id"].startswith("ESC-SR-")

        co = CostDynamicOptimizer()
        cr = co.run(None)
        assert cr["optimization_id"].startswith("ESC-CO-")

        sp = SupplierBehaviorPredictor()
        sr = sp.run(None)
        assert sr["prediction_id"].startswith("ESC-SB-")

        gi = GlobalInventoryLinkageAnalyzer()
        gr = gi.run(None)
        assert gr["linkage_id"].startswith("ESC-GI-")

        es = EconomicShockSimulator()
        er = es.run(None)
        assert er["simulation_id"].startswith("ESC-ES-")

        ps = ProcurementStrategyOptimizer()
        pr = ps.run(None)
        assert pr["strategy_id"].startswith("ESC-PS-")

        lr = LogisticsResilienceAnalyzer()
        lrr = lr.run(None)
        assert lrr["metric_id"].startswith("ESC-LR-")


class TestListIsolation:
    def test_affected_suppliers_isolation(self):
        data = {"affected_suppliers": ["S1", "S2"]}
        a = SupplyChainRiskAssessor()
        r = a.run(data)
        data["affected_suppliers"].append("S3")
        assert r["affected_suppliers"] == ["S1", "S2"]

    def test_mitigation_isolation(self):
        data = {"mitigation_strategies": ["M1"]}
        a = SupplyChainRiskAssessor()
        r = a.run(data)
        data["mitigation_strategies"].append("M2")
        assert r["mitigation_strategies"] == ["M1"]


class TestCostSavings:
    def test_savings_calculation(self):
        a = CostDynamicOptimizer()
        r = a.run({"cost_before": 100.0, "cost_after": 75.0})
        assert r["savings_percentage"] == 0.25

    def test_savings_zero_before(self):
        a = CostDynamicOptimizer()
        r = a.run({"cost_before": 0.0, "cost_after": 50.0})
        assert r["savings_percentage"] == 0.0

    def test_savings_no_change(self):
        a = CostDynamicOptimizer()
        r = a.run({"cost_before": 100.0, "cost_after": 100.0})
        assert r["savings_percentage"] == 0.0


class TestShockRecovery:
    def test_recovery_estimation(self):
        a = EconomicShockSimulator()
        r = a.run({"shock_magnitude": 0.5})
        assert r["recovery_time_estimate"] == 50.0

    def test_recovery_zero_shock(self):
        a = EconomicShockSimulator()
        r = a.run({"shock_magnitude": 0.0})
        assert r["recovery_time_estimate"] == 0.0

    def test_recovery_max_shock(self):
        a = EconomicShockSimulator()
        r = a.run({"shock_magnitude": 1.0})
        assert r["recovery_time_estimate"] == 100.0


class TestComponentClamping:
    def test_risk_score_clamped_high(self):
        a = SupplyChainRiskAssessor()
        r = a.run({"risk_score": 2.0})
        assert r["risk_score"] == 1.0

    def test_risk_score_clamped_low(self):
        a = SupplyChainRiskAssessor()
        r = a.run({"risk_score": -0.5})
        assert r["risk_score"] == 0.0

    def test_negative_cost_clamped(self):
        a = CostDynamicOptimizer()
        r = a.run({"cost_before": -100.0})
        assert r["cost_before"] == 0.0

    def test_negative_routes_clamped(self):
        a = LogisticsResilienceAnalyzer()
        r = a.run({"alternative_routes": -5})
        assert r["alternative_routes"] == 0
