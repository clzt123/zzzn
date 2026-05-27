"""tests/unit/test_cost.py — tests for cost intelligence engine"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from operations.cost.schemas import (
    CostIntelligenceReport,
    TokenCostForecast,
    VendorCostBreakdown,
    RCACostAnalysis,
    TenantCostAttribution,
    AnomalyCostDetection,
    IdleResourceDetection,
    EfficiencyScore,
    CostHotspot,
    MonthlyProjection,
)
from operations.cost.forecast import TokenCostForecaster
from operations.cost.vendor_optimizer import VendorCostOptimizer
from operations.cost.rca_cost import RCACostAnalyzer
from operations.cost.tenant_attribution import TenantCostAttributor
from operations.cost.anomaly_detection import CostAnomalyDetector
from operations.cost.idle_detection import IdleResourceDetector
from operations.cost.efficiency import EfficiencyScorer
from operations.cost.snapshot_store import CostSnapshotStore
from operations.cost.engine import CostIntelligenceEngine
from operations.cost.reporter import CostReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestCostSchemas:
    def test_forecast_defaults(self):
        f = TokenCostForecast(forecast_id="F1", vendor="openai")
        assert f.trend == "stable"
        assert f.confidence == 0.8

    def test_vendor_breakdown_defaults(self):
        vb = VendorCostBreakdown(breakdown_id="B1", vendor="openai")
        assert vb.total_cost == 0.0
        assert vb.percentage_of_total == 0.0

    def test_anomaly_detection_defaults(self):
        ad = AnomalyCostDetection(detection_id="A1", vendor="openai")
        assert ad.is_anomaly is False
        assert ad.severity == "none"

    def test_idle_resource_defaults(self):
        ir = IdleResourceDetection(detection_id="I1", resource_type="gpu", resource_id="gpu-0")
        assert ir.is_idle is False

    def test_efficiency_score_defaults(self):
        es = EfficiencyScore(score_id="E1", resource_type="gpu")
        assert es.grade == "C"

    def test_report_version(self):
        report = CostIntelligenceReport(report_id="CR-001")
        assert report.__version__ == "1.0.0"


# ---------------------------------------------------------------------------
# Forecast
# ---------------------------------------------------------------------------

class TestTokenCostForecaster:
    def test_insufficient_data(self):
        forecaster = TokenCostForecaster()
        result = forecaster.forecast("openai")
        assert result.trend == "stable"
        assert result.confidence == 0.3

    def test_rising_trend(self):
        forecaster = TokenCostForecaster()
        result = forecaster.forecast("openai", daily_costs=[10.0, 12.0, 14.0, 16.0, 18.0])
        assert result.trend == "rising"

    def test_falling_trend(self):
        forecaster = TokenCostForecaster()
        result = forecaster.forecast("openai", daily_costs=[18.0, 16.0, 14.0, 12.0, 10.0])
        assert result.trend == "falling"

    def test_stable_trend(self):
        forecaster = TokenCostForecaster()
        result = forecaster.forecast("openai", daily_costs=[10.0, 10.1, 9.9, 10.0, 10.05])
        assert result.trend == "stable"


# ---------------------------------------------------------------------------
# Vendor Optimizer
# ---------------------------------------------------------------------------

class TestVendorCostOptimizer:
    def test_analyze(self):
        opt = VendorCostOptimizer()
        breakdowns = opt.analyze(
            vendor_costs={"anthropic": 100.0, "openai": 50.0},
            vendor_tokens={"anthropic": 10000, "openai": 8000},
        )
        assert len(breakdowns) == 2

    def test_cheapest_vendor(self):
        opt = VendorCostOptimizer()
        breakdowns = opt.analyze(vendor_costs={"anthropic": 100.0, "openai": 50.0})
        cheapest = opt.cheapest_vendor(breakdowns)
        assert cheapest is not None
        assert cheapest.vendor == "openai"

    def test_recommend_switch(self):
        opt = VendorCostOptimizer()
        breakdowns = opt.analyze(vendor_costs={"anthropic": 100.0, "openai": 50.0})
        rec = opt.recommend_switch("anthropic", breakdowns)
        assert rec is not None
        assert rec.vendor == "openai"


# ---------------------------------------------------------------------------
# RCA Cost
# ---------------------------------------------------------------------------

class TestRCACostAnalyzer:
    def test_no_success(self):
        analyzer = RCACostAnalyzer()
        result = analyzer.analyze(total_rca_attempts=10, successful_rcas=0, total_token_cost=50.0)
        assert result.efficiency_ratio == 0.0

    def test_all_success(self):
        analyzer = RCACostAnalyzer()
        result = analyzer.analyze(total_rca_attempts=10, successful_rcas=10, total_token_cost=100.0)
        assert result.efficiency_ratio == 1.0
        assert result.cost_per_successful_rca == 10.0


# ---------------------------------------------------------------------------
# Tenant Attribution
# ---------------------------------------------------------------------------

class TestTenantCostAttributor:
    def test_attribute(self):
        attributor = TenantCostAttributor()
        attr = attributor.attribute("tenant-1", total_cost=50.0, token_usage=5000)
        assert attr.tenant_id == "tenant-1"
        assert attr.total_cost == 50.0

    def test_compute_percentages(self):
        attributor = TenantCostAttributor()
        attrs = [
            attributor.attribute("t1", total_cost=30.0),
            attributor.attribute("t2", total_cost=70.0),
        ]
        attributor.compute_percentages(attrs)
        assert attrs[0].percentage_of_platform_total == 30.0
        assert attrs[1].percentage_of_platform_total == 70.0

    def test_top_tenants(self):
        attributor = TenantCostAttributor()
        attrs = [
            attributor.attribute("t1", total_cost=10.0),
            attributor.attribute("t2", total_cost=50.0),
            attributor.attribute("t3", total_cost=30.0),
        ]
        top = attributor.top_tenants(attrs, n=2)
        assert len(top) == 2
        assert top[0].tenant_id == "t2"


# ---------------------------------------------------------------------------
# Anomaly Detection
# ---------------------------------------------------------------------------

class TestCostAnomalyDetector:
    def test_no_history(self):
        detector = CostAnomalyDetector()
        result = detector.detect("openai", current_cost=100.0)
        assert result.is_anomaly is False

    def test_not_anomaly(self):
        detector = CostAnomalyDetector()
        result = detector.detect("openai", current_cost=105.0, historical_costs=[90.0, 110.0, 95.0, 105.0, 100.0])
        assert result.is_anomaly is False

    def test_high_anomaly(self):
        detector = CostAnomalyDetector()
        result = detector.detect("openai", current_cost=500.0, historical_costs=[100.0, 102.0, 98.0, 103.0, 100.0])
        assert result.is_anomaly is True
        assert result.severity in ("high", "critical")


# ---------------------------------------------------------------------------
# Idle Detection
# ---------------------------------------------------------------------------

class TestIdleResourceDetector:
    def test_detect_idle(self):
        detector = IdleResourceDetector()
        result = detector.detect("gpu", "gpu-1", utilization_pct=5.0, monthly_cost=500.0)
        assert result.is_idle is True
        assert result.estimated_monthly_waste == 500.0

    def test_detect_active(self):
        detector = IdleResourceDetector()
        result = detector.detect("gpu", "gpu-1", utilization_pct=80.0)
        assert result.is_idle is False

    def test_total_waste(self):
        detector = IdleResourceDetector()
        detections = [
            IdleResourceDetection(detection_id="I1", resource_type="gpu", resource_id="g-1", is_idle=True, estimated_monthly_waste=100.0),
            IdleResourceDetection(detection_id="I2", resource_type="cpu", resource_id="c-1", is_idle=False),
            IdleResourceDetection(detection_id="I3", resource_type="gpu", resource_id="g-2", is_idle=True, estimated_monthly_waste=200.0),
        ]
        assert detector.total_waste(detections) == 300.0


# ---------------------------------------------------------------------------
# Efficiency
# ---------------------------------------------------------------------------

class TestEfficiencyScorer:
    def test_high_efficiency(self):
        scorer = EfficiencyScorer()
        result = scorer.score("gpu", avg_utilization_pct=95.0, peak_utilization_pct=100.0)
        assert result.grade == "A"

    def test_low_efficiency(self):
        scorer = EfficiencyScorer()
        result = scorer.score("gpu", avg_utilization_pct=15.0, peak_utilization_pct=100.0)
        assert result.grade == "F"


# ---------------------------------------------------------------------------
# Snapshot Store
# ---------------------------------------------------------------------------

class TestCostSnapshotStore:
    def test_save_and_load(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            store = CostSnapshotStore(store_dir=tmpdir)
            report = CostIntelligenceReport(report_id="CR-001")
            snapshot_id = store.save(report)
            assert snapshot_id.startswith("snapshot-")
            loaded = store.load(snapshot_id)
            assert loaded is not None
            assert loaded.report_id == "CR-001"

    def test_list_snapshots(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            store = CostSnapshotStore(store_dir=tmpdir)
            report = CostIntelligenceReport(report_id="CR-001")
            store.save(report)
            snapshots = store.list_snapshots()
            assert len(snapshots) == 1


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestCostIntelligenceEngine:
    def test_singleton(self):
        e1 = CostIntelligenceEngine.get_instance()
        e2 = CostIntelligenceEngine.get_instance()
        assert e1 is e2
        CostIntelligenceEngine.reset_instance()

    def test_analyze_empty(self):
        engine = CostIntelligenceEngine()
        report = engine.analyze()
        assert isinstance(report, CostIntelligenceReport)
        assert report.overall_result == "pending"
        CostIntelligenceEngine.reset_instance()

    def test_analyze_with_data(self):
        engine = CostIntelligenceEngine()
        report = engine.analyze(data={
            "vendor_costs": {"openai": 50.0, "anthropic": 100.0},
            "vendor_tokens": {"openai": 5000, "anthropic": 8000},
            "vendor_histories": {"openai": [48.0, 49.0, 51.0, 50.0, 52.0]},
            "rca_attempts": 20,
            "rca_successes": 15,
            "rca_token_cost": 200.0,
        })
        assert report.overall_result in ("healthy", "pending")
        CostIntelligenceEngine.reset_instance()

    def test_analyze_with_anomaly(self):
        engine = CostIntelligenceEngine()
        report = engine.analyze(data={
            "vendor_costs": {"openai": 500.0},
            "vendor_histories": {"openai": [48.0, 49.0, 51.0, 50.0, 52.0]},
        })
        assert report.overall_result == "critical"
        CostIntelligenceEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestCostReporter:
    def test_export_json(self):
        report = CostIntelligenceReport(report_id="CR-TEST-001")
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CostReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "CR-TEST-001"

    def test_export_markdown(self):
        report = CostIntelligenceReport(
            report_id="CR-TEST-002",
            summary="Cost analysis complete.",
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CostReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "CR-TEST-002" in content
