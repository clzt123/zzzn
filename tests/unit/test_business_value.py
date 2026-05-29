from __future__ import annotations

import copy
import hashlib
import os
import tempfile
import threading
import uuid
from datetime import datetime

import pytest

from operations.optimization.business_value.schemas import (
    PREFIX,
    BusinessValueReport,
    CostVsQualityOptimization,
    DowntimePreventionOptimization,
    OperationalEfficiencyForecast,
    ProductionThroughputIntelligence,
    ROIScoring,
    ScrapReductionIntelligence,
    ValueAttribution,
)
from operations.optimization.business_value.cost_quality_optimizer import CostVsQualityOptimizer
from operations.optimization.business_value.throughput_analyzer import ProductionThroughputAnalyzer
from operations.optimization.business_value.scrap_reducer import ScrapReductionAnalyzer
from operations.optimization.business_value.downtime_preventer import DowntimePreventionOptimizer
from operations.optimization.business_value.roi_scorer import ROIScorer
from operations.optimization.business_value.value_attributor import ValueAttributor
from operations.optimization.business_value.efficiency_forecaster import OperationalEfficiencyForecaster
from operations.optimization.business_value.engine import BusinessValueEngine
from operations.optimization.business_value.reporter import BusinessValueReporter


# ---------------------------------------------------------------------------
# Schema tests
# ---------------------------------------------------------------------------

class TestCostVsQualityOptimizationSchema:
    def test_defaults(self):
        obj = CostVsQualityOptimization()
        assert obj.optimization_id.startswith(f"{PREFIX}-CQ-")
        assert obj.cost_savings == 0.0
        assert obj.quality_score == 0.0
        assert obj.optimization_ratio == 0.0
        assert obj.cost_quality_curve == []
        assert obj.tenant_id == "default"

    def test_custom_values(self):
        obj = CostVsQualityOptimization(
            optimization_id="test-id",
            cost_savings=5000.0,
            quality_score=0.85,
            optimization_ratio=0.75,
            cost_quality_curve=["A", "B"],
            tenant_id="t-1",
        )
        assert obj.optimization_id == "test-id"
        assert obj.cost_savings == 5000.0
        assert obj.quality_score == 0.85
        assert obj.cost_quality_curve == ["A", "B"]
        assert obj.tenant_id == "t-1"

    def test_list_isolation(self):
        obj1 = CostVsQualityOptimization(cost_quality_curve=["X"])
        obj2 = CostVsQualityOptimization(cost_quality_curve=["Y"])
        assert obj1.cost_quality_curve == ["X"]
        assert obj2.cost_quality_curve == ["Y"]


class TestProductionThroughputIntelligenceSchema:
    def test_defaults(self):
        obj = ProductionThroughputIntelligence()
        assert obj.throughput_id.startswith(f"{PREFIX}-PT-")
        assert obj.throughput_rate == 0.0
        assert obj.bottleneck_count == 0
        assert obj.throughput_trend == []
        assert obj.efficiency_score == 0.0

    def test_custom_values(self):
        obj = ProductionThroughputIntelligence(
            throughput_rate=75.0,
            bottleneck_count=2,
            throughput_trend=["up", "steady"],
            efficiency_score=0.75,
            tenant_id="t-2",
        )
        assert obj.throughput_rate == 75.0
        assert obj.bottleneck_count == 2
        assert obj.efficiency_score == 0.75


class TestScrapReductionIntelligenceSchema:
    def test_defaults(self):
        obj = ScrapReductionIntelligence()
        assert obj.scrap_id.startswith(f"{PREFIX}-SR-")
        assert obj.scrap_rate_before == 0.0
        assert obj.scrap_rate_after == 0.0
        assert obj.reduction_percentage == 0.0

    def test_custom_values(self):
        obj = ScrapReductionIntelligence(
            scrap_rate_before=0.10,
            scrap_rate_after=0.03,
            reduction_percentage=0.70,
            scrap_categories=["rework", "waste"],
            tenant_id="t-3",
        )
        assert obj.scrap_rate_before == 0.10
        assert obj.scrap_rate_after == 0.03
        assert obj.reduction_percentage == 0.70


class TestDowntimePreventionOptimizationSchema:
    def test_defaults(self):
        obj = DowntimePreventionOptimization()
        assert obj.downtime_id.startswith(f"{PREFIX}-DP-")
        assert obj.downtime_hours_before == 0.0
        assert obj.downtime_hours_after == 0.0
        assert obj.prevention_score == 0.0

    def test_custom_values(self):
        obj = DowntimePreventionOptimization(
            downtime_hours_before=120.0,
            downtime_hours_after=30.0,
            prevention_score=0.75,
            prevented_incidents=5,
            tenant_id="t-4",
        )
        assert obj.downtime_hours_before == 120.0
        assert obj.downtime_hours_after == 30.0
        assert obj.prevented_incidents == 5


class TestROIScoringSchema:
    def test_defaults(self):
        obj = ROIScoring()
        assert obj.roi_id.startswith(f"{PREFIX}-RO-")
        assert obj.investment_cost == 0.0
        assert obj.return_value == 0.0
        assert obj.roi_ratio == 0.0

    def test_custom_values(self):
        obj = ROIScoring(
            investment_cost=100000.0,
            return_value=250000.0,
            roi_ratio=2.5,
            payback_period_days=146.0,
            roi_attribution=["efficiency", "quality"],
            tenant_id="t-5",
        )
        assert obj.investment_cost == 100000.0
        assert obj.return_value == 250000.0
        assert obj.roi_ratio == 2.5
        assert obj.payback_period_days == 146.0


class TestValueAttributionSchema:
    def test_defaults(self):
        obj = ValueAttribution()
        assert obj.attribution_id.startswith(f"{PREFIX}-VA-")
        assert obj.value_sources == []
        assert obj.attributed_value == 0.0
        assert obj.attribution_confidence == 0.0
        assert obj.value_lineage_hash == ""

    def test_custom_values(self):
        obj = ValueAttribution(
            value_sources=["throughput", "quality"],
            attributed_value=15000.0,
            attribution_confidence=0.9,
            value_lineage_hash="abc123",
            tenant_id="t-6",
        )
        assert obj.value_sources == ["throughput", "quality"]
        assert obj.attributed_value == 15000.0


class TestOperationalEfficiencyForecastSchema:
    def test_defaults(self):
        obj = OperationalEfficiencyForecast()
        assert obj.forecast_id.startswith(f"{PREFIX}-EF-")
        assert obj.forecast_horizon_days == 0.0
        assert obj.predicted_efficiency_gain == 0.0
        assert obj.forecast_confidence == 0.0

    def test_custom_values(self):
        obj = OperationalEfficiencyForecast(
            forecast_horizon_days=90.0,
            predicted_efficiency_gain=0.25,
            forecast_confidence=0.80,
            efficiency_trajectory=["stable", "increase"],
            tenant_id="t-7",
        )
        assert obj.forecast_horizon_days == 90.0
        assert obj.predicted_efficiency_gain == 0.25
        assert obj.forecast_confidence == 0.80


class TestBusinessValueReportSchema:
    def test_defaults(self):
        report = BusinessValueReport()
        assert report.report_id.startswith(f"{PREFIX}-")
        assert isinstance(report.generated_at, datetime)
        assert report.overall_business_value_score == 0.0
        assert report.summary == ""
        assert report.cost_vs_quality_optimization is None
        assert report.production_throughput_intelligence is None
        assert report.scrap_reduction_intelligence is None
        assert report.downtime_prevention_optimization is None
        assert report.roi_scoring is None
        assert report.value_attribution is None
        assert report.operational_efficiency_forecast is None


# ---------------------------------------------------------------------------
# Component tests
# ---------------------------------------------------------------------------

class TestCostVsQualityOptimizer:
    def test_run_defaults(self):
        comp = CostVsQualityOptimizer()
        result = comp.run()
        assert result["cost_savings"] == 0.0
        assert result["quality_score"] == 0.0
        assert result["optimization_ratio"] == 0.0
        assert result["tenant_id"] == "default"

    def test_run_custom(self):
        comp = CostVsQualityOptimizer()
        data = {"cost_savings": 5000, "quality_score": 0.9, "cost_quality_curve": ["A"], "tenant_id": "t-cq"}
        result = comp.run(data)
        assert result["cost_savings"] == 5000.0
        assert result["quality_score"] == 0.9
        assert result["optimization_ratio"] > 0
        assert result["cost_quality_curve"] == ["A"]
        assert result["tenant_id"] == "t-cq"

    def test_to_schema(self):
        comp = CostVsQualityOptimizer()
        data = {"cost_savings": 3000, "quality_score": 0.8, "tenant_id": "t-cq2"}
        result = comp.run(data)
        schema = comp.to_schema(result)
        assert isinstance(schema, CostVsQualityOptimization)
        assert schema.cost_savings == 3000.0
        assert schema.quality_score == 0.8


class TestProductionThroughputAnalyzer:
    def test_run_defaults(self):
        comp = ProductionThroughputAnalyzer()
        result = comp.run()
        assert result["throughput_rate"] == 0.0
        assert result["bottleneck_count"] == 0
        assert result["efficiency_score"] == 0.0
        assert result["tenant_id"] == "default"

    def test_run_custom(self):
        comp = ProductionThroughputAnalyzer()
        data = {"throughput_rate": 85, "bottleneck_count": 3, "throughput_trend": ["up"], "tenant_id": "t-pt"}
        result = comp.run(data)
        assert result["throughput_rate"] == 85.0
        assert result["bottleneck_count"] == 3
        assert result["efficiency_score"] == 0.85
        assert result["tenant_id"] == "t-pt"

    def test_to_schema(self):
        comp = ProductionThroughputAnalyzer()
        result = comp.run({"throughput_rate": 50, "tenant_id": "t-pt2"})
        schema = comp.to_schema(result)
        assert isinstance(schema, ProductionThroughputIntelligence)
        assert schema.efficiency_score == 0.5


class TestScrapReductionAnalyzer:
    def test_run_defaults(self):
        comp = ScrapReductionAnalyzer()
        result = comp.run()
        assert result["scrap_rate_before"] == 0.0
        assert result["scrap_rate_after"] == 0.0
        assert result["reduction_percentage"] == 1.0  # both zero = 100% reduction
        assert result["tenant_id"] == "default"

    def test_run_custom(self):
        comp = ScrapReductionAnalyzer()
        data = {"scrap_rate_before": 0.2, "scrap_rate_after": 0.05, "scrap_categories": ["rework"], "tenant_id": "t-sr"}
        result = comp.run(data)
        assert result["scrap_rate_before"] == 0.2
        assert result["scrap_rate_after"] == 0.05
        assert result["reduction_percentage"] == 0.75
        assert result["tenant_id"] == "t-sr"

    def test_hash_evidence(self):
        comp = ScrapReductionAnalyzer()
        h1 = comp._hash_evidence(0.2, 0.05)
        h2 = comp._hash_evidence(0.2, 0.05)
        assert h1 == h2
        assert len(h1) == 64

    def test_hash_deterministic(self):
        comp = ScrapReductionAnalyzer()
        data = {"scrap_rate_before": 0.15, "scrap_rate_after": 0.03}
        r1 = comp.run(data)
        r2 = comp.run(data)
        assert r1["evidence_hash"] == r2["evidence_hash"]

    def test_to_schema(self):
        comp = ScrapReductionAnalyzer()
        result = comp.run({"scrap_rate_before": 0.1, "scrap_rate_after": 0.02, "tenant_id": "t-sr2"})
        schema = comp.to_schema(result)
        assert isinstance(schema, ScrapReductionIntelligence)
        assert schema.reduction_percentage == 0.8


class TestDowntimePreventionOptimizer:
    def test_run_defaults(self):
        comp = DowntimePreventionOptimizer()
        result = comp.run()
        assert result["downtime_hours_before"] == 0.0
        assert result["downtime_hours_after"] == 0.0
        assert result["prevention_score"] == 1.0  # both zero = 100% prevention
        assert result["tenant_id"] == "default"

    def test_run_custom(self):
        comp = DowntimePreventionOptimizer()
        data = {"downtime_hours_before": 100, "downtime_hours_after": 25, "prevented_incidents": 4, "tenant_id": "t-dp"}
        result = comp.run(data)
        assert result["downtime_hours_before"] == 100.0
        assert result["downtime_hours_after"] == 25.0
        assert result["prevention_score"] == 0.75
        assert result["prevented_incidents"] == 4
        assert result["tenant_id"] == "t-dp"

    def test_to_schema(self):
        comp = DowntimePreventionOptimizer()
        result = comp.run({"downtime_hours_before": 80, "downtime_hours_after": 20, "tenant_id": "t-dp2"})
        schema = comp.to_schema(result)
        assert isinstance(schema, DowntimePreventionOptimization)
        assert schema.prevention_score == 0.75


class TestROIScorer:
    def test_run_defaults(self):
        comp = ROIScorer()
        result = comp.run()
        assert result["investment_cost"] == 0.0
        assert result["return_value"] == 0.0
        assert result["roi_ratio"] == 0.0
        assert result["payback_period_days"] == 0.0
        assert result["tenant_id"] == "default"

    def test_run_custom(self):
        comp = ROIScorer()
        data = {"investment_cost": 100000, "return_value": 250000, "roi_attribution": ["efficiency"], "tenant_id": "t-roi"}
        result = comp.run(data)
        assert result["investment_cost"] == 100000.0
        assert result["return_value"] == 250000.0
        assert result["roi_ratio"] == 2.5
        assert result["tenant_id"] == "t-roi"

    def test_roi_calculation_positive(self):
        comp = ROIScorer()
        result = comp.run({"investment_cost": 5000, "return_value": 15000})
        assert result["roi_ratio"] == 3.0

    def test_roi_payback_period(self):
        comp = ROIScorer()
        result = comp.run({"investment_cost": 36500, "return_value": 36500})
        assert result["payback_period_days"] == pytest.approx(365.0, rel=1e-9)

    def test_roi_zero_investment(self):
        comp = ROIScorer()
        result = comp.run({"investment_cost": 0, "return_value": 1000})
        assert result["roi_ratio"] == 0.0
        assert result["payback_period_days"] == 0.0

    def test_to_schema(self):
        comp = ROIScorer()
        result = comp.run({"investment_cost": 20000, "return_value": 40000, "tenant_id": "t-roi2"})
        schema = comp.to_schema(result)
        assert isinstance(schema, ROIScoring)
        assert schema.roi_ratio == 2.0


class TestValueAttributor:
    def test_run_defaults(self):
        comp = ValueAttributor()
        result = comp.run()
        assert result["value_sources"] == []
        assert result["attributed_value"] == 0.0
        assert result["attribution_confidence"] == 0.5  # no sources -> default 0.5
        assert result["tenant_id"] == "default"

    def test_run_custom(self):
        comp = ValueAttributor()
        data = {"value_sources": ["quality", "throughput", "scrap"], "attributed_value": 20000, "tenant_id": "t-va"}
        result = comp.run(data)
        assert result["value_sources"] == ["quality", "throughput", "scrap"]
        assert result["attributed_value"] == 20000.0
        assert result["attribution_confidence"] == 0.3
        assert result["tenant_id"] == "t-va"

    def test_value_lineage_hash(self):
        comp = ValueAttributor()
        sources = ["quality", "throughput"]
        result = comp.run({"value_sources": sources})
        expected_hash = hashlib.sha256("quality|throughput".encode("utf-8")).hexdigest()
        assert result["value_lineage_hash"] == expected_hash

    def test_lineage_hash_deterministic(self):
        comp = ValueAttributor()
        r1 = comp.run({"value_sources": ["A", "B", "C"]})
        r2 = comp.run({"value_sources": ["C", "B", "A"]})  # order doesn't matter
        assert r1["value_lineage_hash"] == r2["value_lineage_hash"]

    def test_attribution_confidence(self):
        comp = ValueAttributor()
        result = comp.run({"value_sources": ["s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9", "s10"]})
        assert result["attribution_confidence"] == 1.0

    def test_to_schema(self):
        comp = ValueAttributor()
        result = comp.run({"value_sources": ["quality"], "tenant_id": "t-va2"})
        schema = comp.to_schema(result)
        assert isinstance(schema, ValueAttribution)
        assert schema.attribution_confidence == 0.1


class TestOperationalEfficiencyForecaster:
    def test_run_defaults(self):
        comp = OperationalEfficiencyForecaster()
        result = comp.run()
        assert result["forecast_horizon_days"] == 0.0
        assert result["predicted_efficiency_gain"] == 0.0
        assert result["forecast_confidence"] == 0.5  # no trajectory -> default 0.5
        assert result["tenant_id"] == "default"

    def test_run_custom(self):
        comp = OperationalEfficiencyForecaster()
        data = {"forecast_horizon_days": 182.5, "efficiency_trajectory": ["stable", "increase", "rapid"], "tenant_id": "t-ef"}
        result = comp.run(data)
        assert result["forecast_horizon_days"] == 182.5
        assert result["predicted_efficiency_gain"] == 0.5
        assert result["forecast_confidence"] == 0.6
        assert result["tenant_id"] == "t-ef"

    def test_efficiency_forecast_confidence(self):
        comp = OperationalEfficiencyForecaster()
        result = comp.run({"efficiency_trajectory": ["a", "b", "c", "d", "e"]})
        assert result["forecast_confidence"] == 1.0

    def test_to_schema(self):
        comp = OperationalEfficiencyForecaster()
        result = comp.run({"forecast_horizon_days": 365, "tenant_id": "t-ef2"})
        schema = comp.to_schema(result)
        assert isinstance(schema, OperationalEfficiencyForecast)
        assert schema.predicted_efficiency_gain == 1.0


# ---------------------------------------------------------------------------
# Engine tests
# ---------------------------------------------------------------------------

class TestBusinessValueEngine:
    def setup_method(self):
        BusinessValueEngine.reset_instance()

    def teardown_method(self):
        BusinessValueEngine.reset_instance()

    def test_singleton(self):
        engine1 = BusinessValueEngine.get_instance()
        engine2 = BusinessValueEngine.get_instance()
        assert engine1 is engine2

    def test_reset(self):
        engine1 = BusinessValueEngine.get_instance()
        BusinessValueEngine.reset_instance()
        engine2 = BusinessValueEngine.get_instance()
        assert engine1 is not engine2

    def test_thread_safety(self):
        instances = []

        def get_instance():
            instances.append(BusinessValueEngine.get_instance())

        threads = [threading.Thread(target=get_instance) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        first = instances[0]
        for inst in instances:
            assert inst is first

    def test_empty_data(self):
        engine = BusinessValueEngine.get_instance()
        report = engine.assess()
        assert isinstance(report, BusinessValueReport)
        assert report.report_id.startswith(f"{PREFIX}-")
        assert report.overall_business_value_score == pytest.approx(2.5 / 7.0, rel=1e-9)

    def test_full_data(self):
        engine = BusinessValueEngine.get_instance()
        data = {
            "cost_savings": 10000,
            "quality_score": 0.95,
            "throughput_rate": 80,
            "bottleneck_count": 1,
            "scrap_rate_before": 0.15,
            "scrap_rate_after": 0.03,
            "downtime_hours_before": 200,
            "downtime_hours_after": 40,
            "investment_cost": 50000,
            "return_value": 150000,
            "value_sources": ["quality", "throughput", "scrap", "downtime"],
            "forecast_horizon_days": 180,
            "efficiency_trajectory": ["stable", "up"],
            "tenant_id": "tenant-full",
        }
        report = engine.assess(data)
        assert report.overall_business_value_score > 0
        assert report.summary == "Business value assessment for tenant: tenant-full"

    def test_report_id_prefix(self):
        engine = BusinessValueEngine.get_instance()
        report = engine.assess()
        assert report.report_id.startswith(f"{PREFIX}-")

    def test_determinism(self):
        engine = BusinessValueEngine.get_instance()
        data = {"scrap_rate_before": 0.1, "scrap_rate_after": 0.02, "tenant_id": "det"}
        report1 = engine.assess(data)
        report2 = engine.assess(data)
        assert report1.scrap_reduction_intelligence is not None
        assert report2.scrap_reduction_intelligence is not None
        assert report1.scrap_reduction_intelligence.reduction_percentage == report2.scrap_reduction_intelligence.reduction_percentage

    def test_engine_reset_preserves_tenant_state(self):
        engine1 = BusinessValueEngine.get_instance()
        r1 = engine1.assess({"tenant_id": "tn-1"})
        BusinessValueEngine.reset_instance()
        engine2 = BusinessValueEngine.get_instance()
        r2 = engine2.assess({"tenant_id": "tn-1"})
        assert engine1 is not engine2
        assert r2.report_id.startswith(f"{PREFIX}-")


# ---------------------------------------------------------------------------
# Reporter tests
# ---------------------------------------------------------------------------

class TestBusinessValueReporter:
    def test_json_export(self):
        engine = BusinessValueEngine.get_instance()
        report = engine.assess({"tenant_id": "t-rep-json"})
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = BusinessValueReporter(tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            assert path.endswith(".json")
            import json
            with open(path, "r") as f:
                data = json.load(f)
            assert data["report_id"] == report.report_id

    def test_markdown_export(self):
        engine = BusinessValueEngine.get_instance()
        report = engine.assess({"tenant_id": "t-rep-md"})
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = BusinessValueReporter(tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            assert path.endswith(".md")
            with open(path, "r") as f:
                content = f.read()
            assert "BusinessValue Simulation Report" in content
            assert report.report_id in content

    def test_html_export(self):
        engine = BusinessValueEngine.get_instance()
        report = engine.assess({"tenant_id": "t-rep-html"})
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = BusinessValueReporter(tmpdir)
            path = reporter.export_html(report)
            assert os.path.exists(path)
            assert path.endswith(".html")
            with open(path, "r") as f:
                content = f.read()
            assert "<html" in content
            assert "BusinessValue Simulation Report" in content

    def test_reporter_output_dir_created(self):
        with tempfile.TemporaryDirectory() as base:
            outdir = os.path.join(base, "nested", "reports")
            reporter = BusinessValueReporter(outdir)
            assert os.path.isdir(outdir)


# ---------------------------------------------------------------------------
# Business value grounding tests
# ---------------------------------------------------------------------------

class TestBusinessValueGrounding:
    def test_scrap_reduction_before_after(self):
        comp = ScrapReductionAnalyzer()
        result = comp.run({"scrap_rate_before": 0.2, "scrap_rate_after": 0.05})
        assert result["scrap_rate_before"] == 0.2
        assert result["scrap_rate_after"] == 0.05
        assert result["reduction_percentage"] == 0.75

    def test_downtime_reduction(self):
        comp = DowntimePreventionOptimizer()
        result = comp.run({"downtime_hours_before": 100, "downtime_hours_after": 20})
        assert result["downtime_hours_before"] == 100.0
        assert result["downtime_hours_after"] == 20.0
        assert result["prevention_score"] == 0.8

    def test_throughput_efficiency(self):
        comp = ProductionThroughputAnalyzer()
        result = comp.run({"throughput_rate": 90, "bottleneck_count": 2})
        assert result["efficiency_score"] == 0.9

    def test_all_metrics_are_measurable(self):
        engine = BusinessValueEngine.get_instance()
        data = {
            "cost_savings": 10000,
            "quality_score": 0.9,
            "throughput_rate": 80,
            "bottleneck_count": 1,
            "scrap_rate_before": 0.1,
            "scrap_rate_after": 0.02,
            "downtime_hours_before": 100,
            "downtime_hours_after": 25,
            "investment_cost": 50000,
            "return_value": 200000,
            "value_sources": ["quality", "throughput"],
            "forecast_horizon_days": 180,
            "efficiency_trajectory": ["stable", "up"],
        }
        report = engine.assess(data)
        assert 0.0 <= report.overall_business_value_score <= 1.0
        assert isinstance(report.overall_business_value_score, float)

        if report.cost_vs_quality_optimization is not None:
            assert 0.0 <= report.cost_vs_quality_optimization.optimization_ratio <= 1.0


# ---------------------------------------------------------------------------
# Tenant isolation tests
# ---------------------------------------------------------------------------

class TestTenantIsolation:
    def test_tenant_isolation_in_components(self):
        comp_a = ScrapReductionAnalyzer()
        comp_b = ScrapReductionAnalyzer()

        data_a = {"scrap_rate_before": 0.3, "scrap_rate_after": 0.1, "tenant_id": "tenant-A"}
        data_b = {"scrap_rate_before": 0.5, "scrap_rate_after": 0.2, "tenant_id": "tenant-B"}

        result_a = comp_a.run(data_a)
        result_b = comp_b.run(data_b)

        assert result_a["tenant_id"] == "tenant-A"
        assert result_b["tenant_id"] == "tenant-B"
        assert result_a["reduction_percentage"] != result_b["reduction_percentage"]

    def test_cross_tenant_data_isolation(self):
        engine = BusinessValueEngine.get_instance()

        report_a = engine.assess({
            "tenant_id": "tenant-A",
            "scrap_rate_before": 0.3,
            "scrap_rate_after": 0.05,
        })
        report_b = engine.assess({
            "tenant_id": "tenant-B",
            "scrap_rate_before": 0.1,
            "scrap_rate_after": 0.01,
        })

        assert report_a.scrap_reduction_intelligence is not None
        assert report_b.scrap_reduction_intelligence is not None
        assert report_a.scrap_reduction_intelligence.scrap_rate_before == 0.3
        assert report_b.scrap_reduction_intelligence.scrap_rate_before == 0.1

    def test_prefix(self):
        assert PREFIX == "OBV"

    def test_list_isolation_in_schema(self):
        obj1 = ValueAttribution(value_sources=["A"])
        obj2 = ValueAttribution(value_sources=["B"])
        assert obj1.value_sources == ["A"]
        assert obj2.value_sources == ["B"]
