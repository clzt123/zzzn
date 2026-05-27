from __future__ import annotations

import hashlib
import json
import os
import tempfile
import threading
import uuid

import pytest

from pilot.factory_integration.schemas import (
    PREFIX,
    FalsePositiveRate,
    FactoryPilotReport,
    HallucinationRate,
    MESDataIngestion,
    MTTRImprovement,
    OperatorTrustMetrics,
    ScrapReductionTracking,
    ShadowModeRCA,
)

from pilot.factory_integration.shadow_rca import ShadowRCATracker
from pilot.factory_integration.operator_trust import OperatorTrustScorer
from pilot.factory_integration.mttr_tracker import MTTRImprovementTracker
from pilot.factory_integration.scrap_tracker import ScrapReductionTracker
from pilot.factory_integration.hallucination_monitor import HallucinationRateMonitor
from pilot.factory_integration.false_positive import FalsePositiveRateTracker
from pilot.factory_integration.mes_adapter import MESDataIngestionAdapter
from pilot.factory_integration.engine import FactoryPilotEngine
from pilot.factory_integration.reporter import FactoryPilotReporter


# ---------------------------------------------------------------------------
# Schema default tests
# ---------------------------------------------------------------------------

class TestShadowModeRCADefaults:
    def test_rca_id_has_prefix(self):
        obj = ShadowModeRCA()
        assert obj.rca_id.startswith(f"{PREFIX}-SR-")

    def test_default_values(self):
        obj = ShadowModeRCA()
        assert obj.shadow_rca_count == 0
        assert obj.rca_accuracy == 0.0
        assert obj.production_impact == 0.0
        assert obj.rca_patterns == []
        assert obj.shadow_hash == ""

    def test_version_is_class_attribute(self):
        assert ShadowModeRCA.__version__ == "1.0.0"


class TestOperatorTrustMetricsDefaults:
    def test_trust_id_has_prefix(self):
        obj = OperatorTrustMetrics()
        assert obj.trust_id.startswith(f"{PREFIX}-OT-")

    def test_default_values(self):
        obj = OperatorTrustMetrics()
        assert obj.trust_score == 0.0
        assert obj.intervention_acceptance == 0.0
        assert obj.false_override_rate == 0.0
        assert obj.trust_timeline == []
        assert obj.trust_hash == ""


class TestMTTRImprovementDefaults:
    def test_mttr_id_has_prefix(self):
        obj = MTTRImprovement()
        assert obj.mttr_id.startswith(f"{PREFIX}-MT-")

    def test_default_values(self):
        obj = MTTRImprovement()
        assert obj.mttr_before_ms == 0.0
        assert obj.mttr_after_ms == 0.0
        assert obj.improvement_pct == 0.0
        assert obj.incident_categories == []
        assert obj.evidence_hash == ""


class TestScrapReductionTrackingDefaults:
    def test_tracking_id_has_prefix(self):
        obj = ScrapReductionTracking()
        assert obj.tracking_id.startswith(f"{PREFIX}-SC-")

    def test_default_values(self):
        obj = ScrapReductionTracking()
        assert obj.scrap_rate_before == 0.0
        assert obj.scrap_rate_after == 0.0
        assert obj.reduction_pct == 0.0
        assert obj.scrap_categories == []
        assert obj.tenant_id == "default"


class TestHallucinationRateDefaults:
    def test_rate_id_has_prefix(self):
        obj = HallucinationRate()
        assert obj.rate_id.startswith(f"{PREFIX}-HL-")

    def test_default_values(self):
        obj = HallucinationRate()
        assert obj.hallucination_count == 0
        assert obj.total_recommendations == 0
        assert obj.hallucination_rate == 0.0
        assert obj.hallucination_types == []
        assert obj.severity_distribution == ""


class TestFalsePositiveRateDefaults:
    def test_fp_id_has_prefix(self):
        obj = FalsePositiveRate()
        assert obj.fp_id.startswith(f"{PREFIX}-FP-")

    def test_default_values(self):
        obj = FalsePositiveRate()
        assert obj.false_positives == 0
        assert obj.true_positives == 0
        assert obj.false_positive_rate == 0.0
        assert obj.rate_trend == []
        assert obj.threshold_adjusted is False


class TestMESDataIngestionDefaults:
    def test_ingestion_id_has_prefix(self):
        obj = MESDataIngestion()
        assert obj.ingestion_id.startswith(f"{PREFIX}-ME-")

    def test_default_values(self):
        obj = MESDataIngestion()
        assert obj.mes_streams == 0
        assert obj.ingestion_rate == 0.0
        assert obj.data_freshness_ms == 0.0
        assert obj.mes_sources == []
        assert obj.ingestion_hash == ""


class TestFactoryPilotReportDefaults:
    def test_report_id_has_prefix_and_format(self):
        obj = FactoryPilotReport()
        assert obj.report_id.startswith(f"{PREFIX}-")
        # format: PFI-YYYYMMDD-HHMMSS-8hex
        parts = obj.report_id[len(PREFIX) + 1:].split("-")
        assert len(parts) == 3
        assert len(parts[2]) == 8

    def test_sub_reports_are_none_by_default(self):
        obj = FactoryPilotReport()
        assert obj.shadow_mode_rca is None
        assert obj.operator_trust_metrics is None
        assert obj.mttr_improvement is None
        assert obj.scrap_reduction_tracking is None
        assert obj.hallucination_rate is None
        assert obj.false_positive_rate is None
        assert obj.mes_data_ingestion is None

    def test_default_score_and_summary(self):
        obj = FactoryPilotReport()
        assert obj.overall_pilot_score == 0.0
        assert obj.summary == ""


# ---------------------------------------------------------------------------
# Schema custom data tests
# ---------------------------------------------------------------------------

class TestShadowModeRCACustom:
    def test_custom_values(self):
        obj = ShadowModeRCA(
            shadow_rca_count=42,
            rca_accuracy=0.95,
            production_impact=0.0,
            rca_patterns=["pat_a", "pat_b"],
            shadow_hash="abc123",
        )
        assert obj.shadow_rca_count == 42
        assert obj.rca_accuracy == 0.95
        assert obj.production_impact == 0.0
        assert obj.rca_patterns == ["pat_a", "pat_b"]
        assert obj.shadow_hash == "abc123"


class TestOperatorTrustMetricsCustom:
    def test_custom_values(self):
        obj = OperatorTrustMetrics(
            trust_score=0.88,
            intervention_acceptance=0.90,
            false_override_rate=0.05,
            trust_timeline=["2024-01-01", "2024-02-01"],
            trust_hash="def456",
        )
        assert obj.trust_score == 0.88
        assert obj.intervention_acceptance == 0.90
        assert obj.false_override_rate == 0.05
        assert len(obj.trust_timeline) == 2
        assert obj.trust_hash == "def456"


class TestMTTRImprovementCustom:
    def test_custom_values(self):
        obj = MTTRImprovement(
            mttr_before_ms=10000.0,
            mttr_after_ms=4000.0,
            improvement_pct=0.6,
            incident_categories=["mechanical", "electrical"],
            evidence_hash="ghi789",
        )
        assert obj.mttr_before_ms == 10000.0
        assert obj.mttr_after_ms == 4000.0
        assert obj.improvement_pct == 0.6
        assert obj.incident_categories == ["mechanical", "electrical"]


class TestScrapReductionTrackingCustom:
    def test_custom_tenant(self):
        obj = ScrapReductionTracking(
            scrap_rate_before=0.20,
            scrap_rate_after=0.10,
            reduction_pct=0.5,
            scrap_categories=["waste_a"],
            tenant_id="tenant-42",
        )
        assert obj.scrap_rate_before == 0.20
        assert obj.scrap_rate_after == 0.10
        assert obj.reduction_pct == 0.5
        assert obj.tenant_id == "tenant-42"


class TestHallucinationRateCustom:
    def test_custom_values(self):
        obj = HallucinationRate(
            hallucination_count=3,
            total_recommendations=100,
            hallucination_rate=0.03,
            hallucination_types=["type_a"],
            severity_distribution='{"low": 2, "high": 1}',
        )
        assert obj.hallucination_count == 3
        assert obj.total_recommendations == 100
        assert obj.hallucination_rate == 0.03


class TestFalsePositiveRateCustom:
    def test_custom_values(self):
        obj = FalsePositiveRate(
            false_positives=5,
            true_positives=95,
            false_positive_rate=0.05,
            rate_trend=["decreasing"],
            threshold_adjusted=True,
        )
        assert obj.false_positives == 5
        assert obj.true_positives == 95
        assert obj.false_positive_rate == 0.05
        assert obj.rate_trend == ["decreasing"]
        assert obj.threshold_adjusted is True


class TestMESDataIngestionCustom:
    def test_custom_values(self):
        obj = MESDataIngestion(
            mes_streams=5,
            ingestion_rate=750.0,
            data_freshness_ms=50.0,
            mes_sources=["source_a", "source_b"],
            ingestion_hash="jkl012",
        )
        assert obj.mes_streams == 5
        assert obj.ingestion_rate == 750.0
        assert obj.data_freshness_ms == 50.0
        assert obj.mes_sources == ["source_a", "source_b"]


# ---------------------------------------------------------------------------
# Component run / to_schema tests
# ---------------------------------------------------------------------------

class TestShadowRCATracker:
    def test_run_default(self):
        tracker = ShadowRCATracker()
        result = tracker.run()
        assert result["shadow_rca_count"] == 10
        assert result["rca_accuracy"] == 0.85
        assert result["production_impact"] == 0.0

    def test_run_custom(self):
        tracker = ShadowRCATracker()
        result = tracker.run({"shadow_rca_count": 25, "rca_accuracy": 0.92, "rca_patterns": ["a", "b"]})
        assert result["shadow_rca_count"] == 25
        assert result["rca_accuracy"] == 0.92
        assert result["rca_patterns"] == ["a", "b"]

    def test_to_schema(self):
        tracker = ShadowRCATracker()
        result = tracker.run({"shadow_rca_count": 15, "rca_accuracy": 0.88})
        schema = tracker.to_schema(result)
        assert isinstance(schema, ShadowModeRCA)
        assert schema.shadow_rca_count == 15
        assert schema.rca_accuracy == 0.88
        assert schema.production_impact == 0.0
        assert len(schema.shadow_hash) == 64  # SHA-256 hex

    def test_to_schema_no_production_impact(self):
        tracker = ShadowRCATracker()
        result = tracker.run()
        schema = tracker.to_schema(result)
        assert schema.production_impact == 0.0


class TestOperatorTrustScorer:
    def test_run_default(self):
        scorer = OperatorTrustScorer()
        result = scorer.run()
        assert result["intervention_acceptance"] == 0.80
        assert result["false_override_rate"] == 0.10
        assert result["trust_score"] == pytest.approx(0.72, 0.01)  # 0.80 * (1 - 0.10)

    def test_run_custom(self):
        scorer = OperatorTrustScorer()
        result = scorer.run({"intervention_acceptance": 0.95, "false_override_rate": 0.03, "trust_timeline": ["t1"]})
        assert result["trust_score"] == pytest.approx(0.9215, 0.01)

    def test_to_schema(self):
        scorer = OperatorTrustScorer()
        result = scorer.run()
        schema = scorer.to_schema(result)
        assert isinstance(schema, OperatorTrustMetrics)
        assert len(schema.trust_hash) == 64


class TestMTTRTracker:
    def test_run_default(self):
        tracker = MTTRImprovementTracker()
        result = tracker.run()
        assert result["mttr_before_ms"] == 5000.0
        assert result["mttr_after_ms"] == 3000.0
        assert result["improvement_pct"] == pytest.approx(0.4, 0.01)

    def test_run_no_improvement(self):
        tracker = MTTRImprovementTracker()
        result = tracker.run({"mttr_before_ms": 0.0, "mttr_after_ms": 0.0})
        assert result["improvement_pct"] == 0.0

    def test_to_schema_evidence_hash(self):
        tracker = MTTRImprovementTracker()
        result = tracker.run({"mttr_before_ms": 8000.0, "mttr_after_ms": 4000.0, "incident_categories": ["cat1"]})
        schema = tracker.to_schema(result)
        assert isinstance(schema, MTTRImprovement)
        assert len(schema.evidence_hash) == 64
        assert schema.improvement_pct == 0.5


class TestScrapTracker:
    def test_run_default(self):
        tracker = ScrapReductionTracker()
        result = tracker.run()
        assert result["scrap_rate_before"] == 0.15
        assert result["scrap_rate_after"] == 0.08
        assert result["tenant_id"] == "default"

    def test_tenant_isolation(self):
        tracker = ScrapReductionTracker()
        result_a = tracker.run({"tenant_id": "tenant-A"})
        result_b = tracker.run({"tenant_id": "tenant-B"})
        assert result_a["tenant_id"] == "tenant-A"
        assert result_b["tenant_id"] == "tenant-B"

    def test_reduction_rounding(self):
        tracker = ScrapReductionTracker()
        result = tracker.run({"scrap_rate_before": 0.1234, "scrap_rate_after": 0.0567})
        # reduction = (0.1234 - 0.0567) / 0.1234 = 0.0667 / 0.1234 ≈ 0.5405...
        assert result["reduction_pct"] == pytest.approx(round(0.0667 / 0.1234, 4))

    def test_to_schema(self):
        tracker = ScrapReductionTracker()
        result = tracker.run({"tenant_id": "tenant-99"})
        schema = tracker.to_schema(result)
        assert isinstance(schema, ScrapReductionTracking)
        assert schema.tenant_id == "tenant-99"

    def test_invalid_tenant_falls_back(self):
        tracker = ScrapReductionTracker()
        result = tracker.run({"tenant_id": ""})
        assert result["tenant_id"] == "default"


class TestHallucinationMonitor:
    def test_run_default(self):
        monitor = HallucinationRateMonitor()
        result = monitor.run()
        assert result["hallucination_count"] == 5
        assert result["total_recommendations"] == 100
        assert result["hallucination_rate"] == 0.05

    def test_run_zero_total(self):
        monitor = HallucinationRateMonitor()
        result = monitor.run({"total_recommendations": 0})
        assert result["hallucination_rate"] == 0.0

    def test_to_schema(self):
        monitor = HallucinationRateMonitor()
        result = monitor.run({"hallucination_count": 7, "total_recommendations": 200})
        schema = monitor.to_schema(result)
        assert isinstance(schema, HallucinationRate)
        assert schema.hallucination_rate == pytest.approx(0.035)


class TestFalsePositiveTracker:
    def test_run_default(self):
        tracker = FalsePositiveRateTracker()
        result = tracker.run()
        assert result["false_positives"] == 10
        assert result["true_positives"] == 90
        assert result["false_positive_rate"] == 0.1

    def test_run_zero_total(self):
        tracker = FalsePositiveRateTracker()
        result = tracker.run({"false_positives": 0, "true_positives": 0})
        assert result["false_positive_rate"] == 0.0

    def test_to_schema_with_trend(self):
        tracker = FalsePositiveRateTracker()
        result = tracker.run({"rate_trend": ["stable", "decreasing"], "threshold_adjusted": True})
        schema = tracker.to_schema(result)
        assert isinstance(schema, FalsePositiveRate)
        assert schema.threshold_adjusted is True
        assert schema.rate_trend == ["stable", "decreasing"]


class TestMESAdapter:
    def test_run_default(self):
        adapter = MESDataIngestionAdapter()
        result = adapter.run()
        assert result["mes_streams"] == 3
        assert result["ingestion_rate"] == 500.0
        assert result["data_freshness_ms"] == 150.0

    def test_run_custom(self):
        adapter = MESDataIngestionAdapter()
        result = adapter.run({"mes_streams": 10, "ingestion_rate": 1200.0, "mes_sources": ["s1", "s2"]})
        assert result["mes_streams"] == 10
        assert result["ingestion_rate"] == 1200.0
        assert result["mes_sources"] == ["s1", "s2"]

    def test_to_schema_hash(self):
        adapter = MESDataIngestionAdapter()
        result = adapter.run()
        schema = adapter.to_schema(result)
        assert isinstance(schema, MESDataIngestion)
        assert len(schema.ingestion_hash) == 64


# ---------------------------------------------------------------------------
# Engine tests
# ---------------------------------------------------------------------------

class TestFactoryPilotEngine:
    def test_singleton(self):
        FactoryPilotEngine.reset_instance()
        e1 = FactoryPilotEngine.get_instance()
        e2 = FactoryPilotEngine.get_instance()
        assert e1 is e2

    def test_reset(self):
        FactoryPilotEngine.reset_instance()
        e1 = FactoryPilotEngine.get_instance()
        FactoryPilotEngine.reset_instance()
        e2 = FactoryPilotEngine.get_instance()
        assert e1 is not e2

    def test_assess_returns_report(self):
        FactoryPilotEngine.reset_instance()
        engine = FactoryPilotEngine.get_instance()
        report = engine.assess()
        assert isinstance(report, FactoryPilotReport)
        assert report.shadow_mode_rca is not None
        assert report.operator_trust_metrics is not None
        assert report.mttr_improvement is not None
        assert report.scrap_reduction_tracking is not None
        assert report.hallucination_rate is not None
        assert report.false_positive_rate is not None
        assert report.mes_data_ingestion is not None

    def test_assess_with_data(self):
        FactoryPilotEngine.reset_instance()
        engine = FactoryPilotEngine.get_instance()
        report = engine.assess({
            "shadow_rca": {"shadow_rca_count": 20, "rca_accuracy": 0.99},
            "operator_trust": {"intervention_acceptance": 0.95, "false_override_rate": 0.02},
            "mttr": {"mttr_before_ms": 10000, "mttr_after_ms": 2000},
            "scrap": {"scrap_rate_before": 0.30, "scrap_rate_after": 0.10},
            "hallucination": {"hallucination_count": 1, "total_recommendations": 100},
            "false_positive": {"false_positives": 1, "true_positives": 99},
            "mes": {"mes_streams": 8, "ingestion_rate": 900.0},
        })
        assert report.overall_pilot_score > 0.0
        assert len(report.summary) > 0

    def test_report_id_format(self):
        FactoryPilotEngine.reset_instance()
        engine = FactoryPilotEngine.get_instance()
        report = engine.assess()
        assert report.report_id.startswith("PFI-")
        parts = report.report_id[4:].split("-")
        assert len(parts) == 3

    def test_overall_score_between_zero_and_one(self):
        FactoryPilotEngine.reset_instance()
        engine = FactoryPilotEngine.get_instance()
        report = engine.assess()
        assert 0.0 <= report.overall_pilot_score <= 1.0

    def test_thread_safety_singleton(self):
        FactoryPilotEngine.reset_instance()
        instances: list[FactoryPilotEngine] = []

        def _get() -> None:
            instances.append(FactoryPilotEngine.get_instance())

        threads = [threading.Thread(target=_get) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        first = instances[0]
        for inst in instances:
            assert inst is first

    def test_determinism_same_input(self):
        FactoryPilotEngine.reset_instance()
        e1 = FactoryPilotEngine.get_instance()
        r1 = e1.assess({"shadow_rca": {"shadow_rca_count": 10, "rca_accuracy": 1.0}})

        FactoryPilotEngine.reset_instance()
        e2 = FactoryPilotEngine.get_instance()
        r2 = e2.assess({"shadow_rca": {"shadow_rca_count": 10, "rca_accuracy": 1.0}})

        # Same input, same component defaults should produce same score
        assert r1.overall_pilot_score == r2.overall_pilot_score


# ---------------------------------------------------------------------------
# Reporter tests
# ---------------------------------------------------------------------------

class TestFactoryPilotReporter:
    @pytest.fixture
    def report(self):
        FactoryPilotEngine.reset_instance()
        engine = FactoryPilotEngine.get_instance()
        return engine.assess({
            "scrap": {"tenant_id": "test-tenant"},
        })

    def test_export_json(self, report):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = FactoryPilotReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            assert path.endswith(".json")
            with open(path, "r") as fh:
                data = json.load(fh)
            assert data["report_id"] == report.report_id
            assert isinstance(data["overall_pilot_score"], float)

    def test_export_markdown(self, report):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = FactoryPilotReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            assert path.endswith(".md")
            with open(path, "r") as fh:
                text = fh.read()
            assert "FactoryPilot Simulation Report" in text
            assert report.report_id in text

    def test_export_html(self, report):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = FactoryPilotReporter(output_dir=tmpdir)
            path = reporter.export_html(report)
            assert os.path.exists(path)
            assert path.endswith(".html")
            with open(path, "r") as fh:
                text = fh.read()
            assert "<h1>FactoryPilot Simulation Report</h1>" in text
            assert report.report_id in text

    def test_output_dir_default(self):
        reporter = FactoryPilotReporter()
        assert isinstance(reporter.output_dir, str)


# ---------------------------------------------------------------------------
# Special correctness tests
# ---------------------------------------------------------------------------

class TestShadowModeSafety:
    """Verify shadow mode guarantees zero production impact."""

    def test_always_zero_production_impact(self):
        tracker = ShadowRCATracker()
        # no matter what data is passed, production_impact must be 0.0
        result = tracker.run({"dummy": 999})
        schema = tracker.to_schema(result)
        assert schema.production_impact == 0.0

    def test_engine_shadow_production_impact_zero(self):
        FactoryPilotEngine.reset_instance()
        engine = FactoryPilotEngine.get_instance()
        report = engine.assess()
        assert report.shadow_mode_rca is not None
        assert report.shadow_mode_rca.production_impact == 0.0


class TestMTTRImprovementCalculation:
    def test_improvement_pct_is_accurate(self):
        tracker = MTTRImprovementTracker()
        result = tracker.run({"mttr_before_ms": 100.0, "mttr_after_ms": 25.0})
        assert result["improvement_pct"] == 0.75

    def test_before_zero_handled(self):
        tracker = MTTRImprovementTracker()
        result = tracker.run({"mttr_before_ms": 0.0, "mttr_after_ms": 100.0})
        assert result["improvement_pct"] == 0.0


class TestScrapReductionPrecision:
    def test_reduction_rounded_to_4(self):
        tracker = ScrapReductionTracker()
        result = tracker.run({"scrap_rate_before": 0.3333, "scrap_rate_after": 0.1111})
        reduction = result["reduction_pct"]
        # should have at most 4 decimal digits
        as_str = f"{reduction:.10f}"
        decimal_part = as_str.split(".")[1] if "." in as_str else ""
        assert len(decimal_part) <= 4 or decimal_part[4:] == "0" * (len(decimal_part) - 4)


class TestTenantIsolation:
    def test_different_tenants_independent(self):
        tracker = ScrapReductionTracker()
        r1 = tracker.run({"tenant_id": "alpha", "scrap_rate_before": 0.5, "scrap_rate_after": 0.4})
        r2 = tracker.run({"tenant_id": "beta", "scrap_rate_before": 0.9, "scrap_rate_after": 0.3})
        assert r1["tenant_id"] == "alpha"
        assert r2["tenant_id"] == "beta"

    def test_empty_tenant_defaults(self):
        tracker = ScrapReductionTracker()
        r = tracker.run({"tenant_id": None})
        assert r["tenant_id"] == "default"


class TestHallucinationRateEdgeCases:
    def test_rate_zero_when_total_zero(self):
        monitor = HallucinationRateMonitor()
        result = monitor.run({"hallucination_count": 10, "total_recommendations": 0})
        assert result["hallucination_rate"] == 0.0

    def test_rate_one_when_all_hallucinate(self):
        monitor = HallucinationRateMonitor()
        result = monitor.run({"hallucination_count": 50, "total_recommendations": 50})
        assert result["hallucination_rate"] == 1.0


class TestFalsePositiveRateEdgeCases:
    def test_fpr_zero_when_no_fp(self):
        tracker = FalsePositiveRateTracker()
        result = tracker.run({"false_positives": 0, "true_positives": 100})
        assert result["false_positive_rate"] == 0.0

    def test_fpr_one_when_all_fp(self):
        tracker = FalsePositiveRateTracker()
        result = tracker.run({"false_positives": 100, "true_positives": 0})
        assert result["false_positive_rate"] == 1.0


class TestPrefix:
    def test_prefix_is_pfi(self):
        assert PREFIX == "PFI"

    def test_all_schema_ids_use_prefix(self):
        sr = ShadowModeRCA()
        ot = OperatorTrustMetrics()
        mt = MTTRImprovement()
        sc = ScrapReductionTracking()
        hl = HallucinationRate()
        fp = FalsePositiveRate()
        me = MESDataIngestion()
        report = FactoryPilotReport()
        assert sr.rca_id.startswith("PFI-SR-")
        assert ot.trust_id.startswith("PFI-OT-")
        assert mt.mttr_id.startswith("PFI-MT-")
        assert sc.tracking_id.startswith("PFI-SC-")
        assert hl.rate_id.startswith("PFI-HL-")
        assert fp.fp_id.startswith("PFI-FP-")
        assert me.ingestion_id.startswith("PFI-ME-")
        assert report.report_id.startswith("PFI-")


class TestListIsolation:
    """Verify that list fields are not shared between instances."""

    def test_rca_patterns_isolation(self):
        a = ShadowModeRCA(rca_patterns=["x"])
        b = ShadowModeRCA()
        assert b.rca_patterns == []
        a.rca_patterns.append("y")
        assert b.rca_patterns == []

    def test_trust_timeline_isolation(self):
        a = OperatorTrustMetrics(trust_timeline=["a"])
        b = OperatorTrustMetrics()
        assert b.trust_timeline == []
        a.trust_timeline.append("b")
        assert b.trust_timeline == []

    def test_incident_categories_isolation(self):
        a = MTTRImprovement(incident_categories=["c"])
        b = MTTRImprovement()
        assert b.incident_categories == []

    def test_scrap_categories_isolation(self):
        a = ScrapReductionTracking(scrap_categories=["d"])
        b = ScrapReductionTracking()
        assert b.scrap_categories == []

    def test_hallucination_types_isolation(self):
        a = HallucinationRate(hallucination_types=["e"])
        b = HallucinationRate()
        assert b.hallucination_types == []

    def test_rate_trend_isolation(self):
        a = FalsePositiveRate(rate_trend=["up"])
        b = FalsePositiveRate()
        assert b.rate_trend == []

    def test_mes_sources_isolation(self):
        a = MESDataIngestion(mes_sources=["f"])
        b = MESDataIngestion()
        assert b.mes_sources == []


class TestHashing:
    def test_shadow_hash_uses_sha256(self):
        tracker = ShadowRCATracker()
        schema = tracker.to_schema(tracker.run())
        assert len(schema.shadow_hash) == 64
        assert all(c in "0123456789abcdef" for c in schema.shadow_hash)

    def test_trust_hash_uses_sha256(self):
        scorer = OperatorTrustScorer()
        schema = scorer.to_schema(scorer.run())
        assert len(schema.trust_hash) == 64

    def test_evidence_hash_uses_sha256(self):
        tracker = MTTRImprovementTracker()
        schema = tracker.to_schema(tracker.run())
        assert len(schema.evidence_hash) == 64

    def test_ingestion_hash_uses_sha256(self):
        adapter = MESDataIngestionAdapter()
        schema = adapter.to_schema(adapter.run())
        assert len(schema.ingestion_hash) == 64
