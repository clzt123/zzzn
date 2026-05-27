"""tests/unit/test_existential_risk.py — unit tests for risk/existential subpackage"""

from __future__ import annotations

import json
import threading
import uuid
from datetime import datetime

import pytest
from pydantic import ValidationError

from risk.existential.schemas import (
    ExistentialGovernanceInstability,
    CivilizationExtinctionForecast,
    SupraIntelligenceCollapsePrediction,
    EcosystemMonocultureRisk,
    ConstitutionalEntropyAnalysis,
    IrreversibleGovernanceDrift,
    CivilizationSurvivabilityScore,
    ExistentialRiskReport,
)
from risk.existential.instability_detector import ExistentialGovernanceInstabilityDetector
from risk.existential.extinction_forecaster import CivilizationExtinctionForecaster
from risk.existential.collapse_predictor import SupraIntelligenceCollapsePredictionEngine
from risk.existential.monoculture_risk import EcosystemMonocultureRiskAnalyzer
from risk.existential.entropy_analyzer import ConstitutionalEntropyAnalyzer
from risk.existential.drift_detector import IrreversibleGovernanceDriftDetector
from risk.existential.survivability_scorer import CivilizationSurvivabilityScorer
from risk.existential.engine import ExistentialRiskEngine
from risk.existential.reporter import ExistentialRiskReporter


# ---------------------------------------------------------------------------
# Schema tests (8 classes x ~3 tests each = 24)
# ---------------------------------------------------------------------------


class TestExistentialGovernanceInstability:
    """Tests for ExistentialGovernanceInstability schema."""

    def test_creation_with_defaults(self):
        inst = ExistentialGovernanceInstability(
            instability_id=f"REX-INS-{uuid.uuid4().hex[:8]}",
        )
        assert inst.instability_sources == []
        assert inst.instability_index == 0.0
        assert inst.cascade_risk == 0.0
        assert isinstance(inst.detected_at, datetime)

    def test_creation_with_data(self):
        inst = ExistentialGovernanceInstability(
            instability_id="REX-INS-abc12345",
            instability_sources=["regulatory divergence", "model drift"],
            instability_index=67.5,
            cascade_risk=45.0,
        )
        assert len(inst.instability_sources) == 2
        assert inst.instability_index == 67.5
        assert inst.cascade_risk == 45.0

    def test_version_is_string(self):
        inst = ExistentialGovernanceInstability(
            instability_id="REX-INS-test",
        )
        assert inst.__version__ == "1.0.0"

    def test_id_prefix(self):
        inst = ExistentialGovernanceInstability(
            instability_id="REX-INS-custom-id",
        )
        assert inst.instability_id.startswith("REX-INS")


class TestCivilizationExtinctionForecast:
    """Tests for CivilizationExtinctionForecast schema."""

    def test_creation_with_defaults(self):
        ext = CivilizationExtinctionForecast(
            extinction_id=f"REX-EXT-{uuid.uuid4().hex[:8]}",
        )
        assert ext.extinction_scenarios == []
        assert ext.extinction_probability == 0.0
        assert ext.time_horizon_years == 100.0
        assert ext.survival_probability == 100.0

    def test_creation_with_data(self):
        ext = CivilizationExtinctionForecast(
            extinction_id="REX-EXT-def67890",
            extinction_scenarios=["AI takeover", "nuclear winter"],
            extinction_probability=12.5,
            time_horizon_years=50.0,
            survival_probability=87.5,
        )
        assert len(ext.extinction_scenarios) == 2
        assert ext.extinction_probability == 12.5
        assert ext.survival_probability == 87.5

    def test_probability_bounds_enforced(self):
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            CivilizationExtinctionForecast(
                extinction_id="REX-EXT-test",
                extinction_probability=150.0,
                survival_probability=-10.0,
            )

    def test_version(self):
        ext = CivilizationExtinctionForecast(
            extinction_id="REX-EXT-vtest",
        )
        assert ext.__version__ == "1.0.0"


class TestSupraIntelligenceCollapsePrediction:
    """Tests for SupraIntelligenceCollapsePrediction schema."""

    def test_creation_with_defaults(self):
        col = SupraIntelligenceCollapsePrediction(
            collapse_id=f"REX-CLP-{uuid.uuid4().hex[:8]}",
        )
        assert col.collapse_indicators == []
        assert col.collapse_probability == 0.0
        assert col.collapse_timeline_months == 12.0
        assert col.early_warning_signals == 0

    def test_creation_with_data(self):
        col = SupraIntelligenceCollapsePrediction(
            collapse_id="REX-CLP-clptest",
            collapse_indicators=["signal degradation", "coherence loss"],
            collapse_probability=55.0,
            collapse_timeline_months=6.0,
            early_warning_signals=4,
        )
        assert col.collapse_probability == 55.0
        assert col.early_warning_signals == 4

    def test_version(self):
        col = SupraIntelligenceCollapsePrediction(
            collapse_id="REX-CLP-vtest",
        )
        assert col.__version__ == "1.0.0"


class TestEcosystemMonocultureRisk:
    """Tests for EcosystemMonocultureRisk schema."""

    def test_creation_with_defaults(self):
        mon = EcosystemMonocultureRisk(
            monoculture_id=f"REX-MON-{uuid.uuid4().hex[:8]}",
        )
        assert mon.dominant_intelligence_type == ""
        assert mon.diversity_index == 0.0
        assert mon.monoculture_vulnerability == 0.0
        assert mon.mitigation_options == []

    def test_creation_with_data(self):
        mon = EcosystemMonocultureRisk(
            monoculture_id="REX-MON-montest",
            dominant_intelligence_type="transformer-arch",
            diversity_index=0.35,
            monoculture_vulnerability=65.0,
            mitigation_options=["Introduce hybrid architectures"],
        )
        assert mon.diversity_index == 0.35
        assert len(mon.mitigation_options) == 1

    def test_version(self):
        mon = EcosystemMonocultureRisk(
            monoculture_id="REX-MON-vtest",
        )
        assert mon.__version__ == "1.0.0"


class TestConstitutionalEntropyAnalysis:
    """Tests for ConstitutionalEntropyAnalysis schema."""

    def test_creation_with_defaults(self):
        ent = ConstitutionalEntropyAnalysis(
            entropy_id=f"REX-ENT-{uuid.uuid4().hex[:8]}",
        )
        assert ent.entropy_sources == []
        assert ent.entropy_rate == 0.0
        assert ent.entropy_acceleration == 0.0
        assert ent.irreversibility_threshold == 50.0

    def test_creation_with_data(self):
        ent = ConstitutionalEntropyAnalysis(
            entropy_id="REX-ENT-enttest",
            entropy_sources=["policy drift", "regulatory entropy"],
            entropy_rate=42.0,
            entropy_acceleration=5.5,
            irreversibility_threshold=65.0,
        )
        assert ent.entropy_rate == 42.0
        assert ent.irreversibility_threshold == 65.0

    def test_version(self):
        ent = ConstitutionalEntropyAnalysis(
            entropy_id="REX-ENT-vtest",
        )
        assert ent.__version__ == "1.0.0"


class TestIrreversibleGovernanceDrift:
    """Tests for IrreversibleGovernanceDrift schema."""

    def test_creation_with_defaults(self):
        drf = IrreversibleGovernanceDrift(
            drift_id=f"REX-DRF-{uuid.uuid4().hex[:8]}",
        )
        assert drf.drift_vector == []
        assert drf.drift_magnitude == 0.0
        assert drf.recovery_possible is True

    def test_creation_with_data(self):
        drf = IrreversibleGovernanceDrift(
            drift_id="REX-DRF-drftest",
            drift_vector=["centralization", "autonomy erosion"],
            drift_magnitude=73.5,
            recovery_possible=False,
        )
        assert drf.drift_magnitude == 73.5
        assert drf.recovery_possible is False

    def test_version(self):
        drf = IrreversibleGovernanceDrift(
            drift_id="REX-DRF-vtest",
        )
        assert drf.__version__ == "1.0.0"


class TestCivilizationSurvivabilityScore:
    """Tests for CivilizationSurvivabilityScore schema."""

    def test_creation_with_defaults(self):
        sur = CivilizationSurvivabilityScore(
            survivability_id=f"REX-SUV-{uuid.uuid4().hex[:8]}",
        )
        assert sur.adaptive_capacity == 0.0
        assert sur.resource_resilience == 0.0
        assert sur.governance_adaptability == 0.0
        assert sur.overall_survivability == 0.0

    def test_creation_with_data(self):
        sur = CivilizationSurvivabilityScore(
            survivability_id="REX-SUV-surtest",
            adaptive_capacity=72.0,
            resource_resilience=68.0,
            governance_adaptability=75.0,
            overall_survivability=71.5,
        )
        assert sur.adaptive_capacity == 72.0
        assert sur.overall_survivability == 71.5

    def test_version(self):
        sur = CivilizationSurvivabilityScore(
            survivability_id="REX-SUV-vtest",
        )
        assert sur.__version__ == "1.0.0"


class TestExistentialRiskReport:
    """Tests for ExistentialRiskReport schema."""

    def test_empty_report(self):
        report = ExistentialRiskReport(
            report_id="REX-20260101-TEST",
        )
        assert report.overall_existential_risk == 0.0
        assert report.summary == ""
        assert report.instability is None
        assert report.extinction_forecast is None

    def test_report_with_components(self):
        inst = ExistentialGovernanceInstability(
            instability_id="REX-INS-rpt001",
            instability_index=45.0,
            cascade_risk=20.0,
        )
        report = ExistentialRiskReport(
            report_id="REX-20260101-RPT",
            instability=inst,
            overall_existential_risk=45.0,
            summary="Test summary",
        )
        assert report.instability is not None
        assert report.instability.instability_index == 45.0
        assert report.summary == "Test summary"

    def test_report_id_format(self):
        report = ExistentialRiskReport(report_id="REX-20260101-120000-abcdef12")
        assert report.report_id.startswith("REX-")

    def test_version(self):
        report = ExistentialRiskReport(report_id="REX-vtest")
        assert report.__version__ == "1.0.0"


# ---------------------------------------------------------------------------
# Component tests (7 components x ~3 tests each = 21)
# ---------------------------------------------------------------------------


class TestInstabilityDetector:
    """Tests for ExistentialGovernanceInstabilityDetector."""

    def test_empty_data(self):
        detector = ExistentialGovernanceInstabilityDetector()
        result = detector.detect({})
        assert result["instability_sources"] == []
        assert result["instability_index"] == 0.0
        assert result["cascade_risk"] == 0.0

    def test_with_sources(self):
        detector = ExistentialGovernanceInstabilityDetector()
        result = detector.detect({
            "sources": ["policy fragmentation", "autonomy loss"],
            "base_index": 30.0,
            "cascade_sources": ["chain A", "chain B"],
        })
        assert len(result["instability_sources"]) == 2
        assert result["instability_index"] > 30.0
        assert result["cascade_risk"] > 0.0

    def test_to_schema(self):
        detector = ExistentialGovernanceInstabilityDetector()
        result = detector.detect({"sources": ["drift"], "base_index": 20.0})
        schema = detector.to_schema(result)
        assert isinstance(schema, ExistentialGovernanceInstability)
        assert schema.instability_id.startswith("REX-INS-")
        assert schema.instability_index > 0.0


class TestExtinctionForecaster:
    """Tests for CivilizationExtinctionForecaster."""

    def test_empty_data(self):
        forecaster = CivilizationExtinctionForecaster()
        result = forecaster.forecast({})
        assert result["extinction_scenarios"] == []
        assert result["extinction_probability"] == 0.0
        assert result["survival_probability"] == 100.0

    def test_with_scenarios(self):
        forecaster = CivilizationExtinctionForecaster()
        result = forecaster.forecast({
            "scenarios": ["AI misalignment", "asteroid impact"],
            "base_probability": 10.0,
        })
        assert len(result["extinction_scenarios"]) == 2
        assert result["extinction_probability"] > 10.0
        assert result["survival_probability"] == 100.0 - result["extinction_probability"]

    def test_mitigation_reduces_risk(self):
        forecaster = CivilizationExtinctionForecaster()
        result_no_mitigation = forecaster.forecast({
            "scenarios": ["catastrophe"],
            "base_probability": 20.0,
            "mitigation_factor": 1.0,
        })
        result_with_mitigation = forecaster.forecast({
            "scenarios": ["catastrophe"],
            "base_probability": 20.0,
            "mitigation_factor": 2.0,
        })
        assert result_with_mitigation["extinction_probability"] < result_no_mitigation["extinction_probability"]

    def test_to_schema(self):
        forecaster = CivilizationExtinctionForecaster()
        result = forecaster.forecast({"scenarios": ["test"]})
        schema = forecaster.to_schema(result)
        assert isinstance(schema, CivilizationExtinctionForecast)
        assert schema.extinction_id.startswith("REX-EXT-")


class TestCollapsePredictionEngine:
    """Tests for SupraIntelligenceCollapsePredictionEngine."""

    def test_empty_data(self):
        engine = SupraIntelligenceCollapsePredictionEngine()
        result = engine.predict({})
        assert result["collapse_indicators"] == []
        assert result["collapse_probability"] == 0.0

    def test_with_indicators(self):
        engine = SupraIntelligenceCollapsePredictionEngine()
        result = engine.predict({
            "indicators": ["coherence decay", "signal loss"],
            "base_probability": 20.0,
            "signal_count": 5,
        })
        assert len(result["collapse_indicators"]) == 2
        assert result["collapse_probability"] > 20.0
        assert result["early_warning_signals"] >= 2

    def test_timeline_shortens_with_high_risk(self):
        engine = SupraIntelligenceCollapsePredictionEngine()
        result = engine.predict({
            "indicators": ["critical failure"] * 15,
            "base_probability": 60.0,
        })
        assert result["collapse_timeline_months"] <= 12.0

    def test_to_schema(self):
        engine = SupraIntelligenceCollapsePredictionEngine()
        result = engine.predict({"indicators": ["test"]})
        schema = engine.to_schema(result)
        assert isinstance(schema, SupraIntelligenceCollapsePrediction)
        assert schema.collapse_id.startswith("REX-CLP-")


class TestMonocultureRiskAnalyzer:
    """Tests for EcosystemMonocultureRiskAnalyzer."""

    def test_empty_data(self):
        analyzer = EcosystemMonocultureRiskAnalyzer()
        result = analyzer.analyze({})
        assert result["dominant_intelligence_type"] == "unknown"
        assert result["diversity_index"] == 0.0
        assert result["monoculture_vulnerability"] == 100.0

    def test_with_diversity(self):
        analyzer = EcosystemMonocultureRiskAnalyzer()
        result = analyzer.analyze({
            "dominant_type": "transformer",
            "diversity_scores": [30, 30, 20, 20],
        })
        assert result["diversity_index"] > 0.0
        assert result["monoculture_vulnerability"] < 100.0

    def test_default_mitigations_generated(self):
        analyzer = EcosystemMonocultureRiskAnalyzer()
        result = analyzer.analyze({
            "dominant_type": "single-arch",
            "diversity_scores": [100],
        })
        # Dominant is 100%, diversity_index ~0, so vulnerability is high
        assert len(result["mitigation_options"]) > 0

    def test_to_schema(self):
        analyzer = EcosystemMonocultureRiskAnalyzer()
        result = analyzer.analyze({"dominant_type": "hybrid", "diversity_scores": [50, 50]})
        schema = analyzer.to_schema(result)
        assert isinstance(schema, EcosystemMonocultureRisk)
        assert schema.monoculture_id.startswith("REX-MON-")


class TestConstitutionalEntropyAnalyzer:
    """Tests for ConstitutionalEntropyAnalyzer."""

    def test_empty_data(self):
        analyzer = ConstitutionalEntropyAnalyzer()
        result = analyzer.analyze({})
        assert result["entropy_sources"] == []
        assert result["entropy_rate"] == 0.0
        assert result["entropy_acceleration"] == 0.0

    def test_with_sources(self):
        analyzer = ConstitutionalEntropyAnalyzer()
        result = analyzer.analyze({
            "sources": ["policy decay", "institutional memory loss"],
            "base_entropy": 25.0,
        })
        assert len(result["entropy_sources"]) == 2
        assert result["entropy_rate"] > 0.0

    def test_threshold_scales_with_acceleration(self):
        analyzer = ConstitutionalEntropyAnalyzer()
        result = analyzer.analyze({
            "sources": ["rapid drift"] * 10,
            "base_entropy": 50.0,
            "acceleration": 30.0,
        })
        assert result["irreversibility_threshold"] > 30.0

    def test_to_schema(self):
        analyzer = ConstitutionalEntropyAnalyzer()
        result = analyzer.analyze({"sources": ["test"]})
        schema = analyzer.to_schema(result)
        assert isinstance(schema, ConstitutionalEntropyAnalysis)
        assert schema.entropy_id.startswith("REX-ENT-")


class TestIrreversibleGovernanceDriftDetector:
    """Tests for IrreversibleGovernanceDriftDetector."""

    def test_empty_data(self):
        detector = IrreversibleGovernanceDriftDetector()
        result = detector.detect({})
        assert result["drift_vector"] == []
        assert result["drift_magnitude"] == 0.0
        assert result["recovery_possible"] is True

    def test_with_vectors(self):
        detector = IrreversibleGovernanceDriftDetector()
        result = detector.detect({
            "vectors": ["centralization", "homogenization"],
            "baseline_magnitude": 20.0,
        })
        assert len(result["drift_vector"]) == 2
        assert result["drift_magnitude"] > 20.0

    def test_recovery_false_for_high_drift(self):
        detector = IrreversibleGovernanceDriftDetector()
        result = detector.detect({
            "vectors": ["v" + str(i) for i in range(10)],
            "baseline_magnitude": 50.0,
        })
        # High magnitude + many vectors = recovery impossible
        assert result["recovery_possible"] is False

    def test_to_schema(self):
        detector = IrreversibleGovernanceDriftDetector()
        result = detector.detect({"vectors": ["test"]})
        schema = detector.to_schema(result)
        assert isinstance(schema, IrreversibleGovernanceDrift)
        assert schema.drift_id.startswith("REX-DRF-")


class TestCivilizationSurvivabilityScorer:
    """Tests for CivilizationSurvivabilityScorer."""

    def test_empty_data(self):
        scorer = CivilizationSurvivabilityScorer()
        result = scorer.score({})
        assert result["adaptive_capacity"] == 50.0
        assert result["resource_resilience"] == 50.0
        assert result["governance_adaptability"] == 50.0
        assert result["overall_survivability"] > 0.0

    def test_custom_scores(self):
        scorer = CivilizationSurvivabilityScorer()
        result = scorer.score({
            "adaptive_capacity": 80.0,
            "resource_resilience": 70.0,
            "governance_adaptability": 90.0,
        })
        assert result["adaptive_capacity"] == 80.0
        assert result["overall_survivability"] > 70.0

    def test_stress_penalty(self):
        scorer = CivilizationSurvivabilityScorer()
        result_no_stress = scorer.score({
            "adaptive_capacity": 80.0,
            "resource_resilience": 80.0,
            "governance_adaptability": 80.0,
        })
        result_with_stress = scorer.score({
            "adaptive_capacity": 80.0,
            "resource_resilience": 80.0,
            "governance_adaptability": 80.0,
            "stress_factors": ["war", "famine", "pandemic"],
        })
        assert result_with_stress["overall_survivability"] < result_no_stress["overall_survivability"]

    def test_to_schema(self):
        scorer = CivilizationSurvivabilityScorer()
        result = scorer.score({})
        schema = scorer.to_schema(result)
        assert isinstance(schema, CivilizationSurvivabilityScore)
        assert schema.survivability_id.startswith("REX-SUV-")


# ---------------------------------------------------------------------------
# Engine tests
# ---------------------------------------------------------------------------


class TestExistentialRiskEngine:
    """Tests for ExistentialRiskEngine singleton."""

    def setup_method(self):
        ExistentialRiskEngine.reset_instance()

    def teardown_method(self):
        ExistentialRiskEngine.reset_instance()

    def test_singleton_returns_same_instance(self):
        e1 = ExistentialRiskEngine.get_instance()
        e2 = ExistentialRiskEngine.get_instance()
        assert e1 is e2

    def test_reset_instance_creates_new(self):
        e1 = ExistentialRiskEngine.get_instance()
        ExistentialRiskEngine.reset_instance()
        e2 = ExistentialRiskEngine.get_instance()
        assert e1 is not e2

    def test_thread_safety(self):
        instances: list = []

        def get_instance():
            instances.append(ExistentialRiskEngine.get_instance())

        threads = [threading.Thread(target=get_instance) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        base = instances[0]
        assert all(inst is base for inst in instances)

    def test_assess_empty_data(self):
        engine = ExistentialRiskEngine.get_instance()
        report = engine.assess({})
        assert isinstance(report, ExistentialRiskReport)
        assert report.overall_existential_risk == 0.0
        assert report.summary == "No data available"
        assert report.instability is None

    def test_assess_full_data(self):
        engine = ExistentialRiskEngine.get_instance()
        data = {
            "instability_data": {"sources": ["source A"], "base_index": 20.0},
            "extinction_data": {"scenarios": ["scenario X"], "base_probability": 10.0},
            "collapse_data": {"indicators": ["indicator 1"]},
            "monoculture_data": {"dominant_type": "gpt", "diversity_scores": [60, 40]},
            "entropy_data": {"sources": ["entropy src"], "base_entropy": 15.0},
            "drift_data": {"vectors": ["drift 1"]},
            "survivability_data": {"adaptive_capacity": 70.0, "resource_resilience": 65.0, "governance_adaptability": 80.0},
        }
        report = engine.assess(data)
        assert report.instability is not None
        assert report.extinction_forecast is not None
        assert report.collapse_prediction is not None
        assert report.monoculture_risk is not None
        assert report.entropy_analysis is not None
        assert report.drift is not None
        assert report.survivability_score is not None
        assert report.overall_existential_risk > 0.0
        assert len(report.summary) > 0

    def test_report_id_format(self):
        engine = ExistentialRiskEngine.get_instance()
        report = engine.assess({})
        assert report.report_id.startswith("REX-")
        parts = report.report_id.split("-")
        assert len(parts) >= 4  # REX-YYYYMMDD-HHMMSS-hash


# ---------------------------------------------------------------------------
# Reporter tests
# ---------------------------------------------------------------------------


class TestExistentialRiskReporter:
    """Tests for ExistentialRiskReporter."""

    def test_export_json(self, tmp_path):
        reporter = ExistentialRiskReporter(output_dir=str(tmp_path))
        report = ExistentialRiskReport(
            report_id="REX-20260101-120000-abc12345",
            overall_existential_risk=42.5,
            summary="Test report",
        )
        path = reporter.export_json(report)
        assert path.endswith(".json")
        with open(path) as f:
            data = json.load(f)
        assert data["report_id"] == "REX-20260101-120000-abc12345"
        assert data["overall_existential_risk"] == 42.5

    def test_export_markdown(self, tmp_path):
        reporter = ExistentialRiskReporter(output_dir=str(tmp_path))
        inst = ExistentialGovernanceInstability(
            instability_id="REX-INS-mdtest",
            instability_index=30.0,
            cascade_risk=10.0,
        )
        report = ExistentialRiskReport(
            report_id="REX-20260101-120000-def67890",
            instability=inst,
            overall_existential_risk=30.0,
            summary="MD test",
        )
        path = reporter.export_markdown(report)
        assert path.endswith(".md")
        content = open(path, encoding="utf-8").read()
        assert "REX-20260101-120000-def67890" in content
        assert "Governance Instability" in content

    def test_export_html(self, tmp_path):
        reporter = ExistentialRiskReporter(output_dir=str(tmp_path))
        report = ExistentialRiskReport(
            report_id="REX-20260101-120000-ghi11223",
            overall_existential_risk=75.0,
            summary="HTML test",
        )
        path = reporter.export_html(report)
        assert path.endswith(".html")
        content = open(path, encoding="utf-8").read()
        assert "<!DOCTYPE html>" in content
        assert "REX-20260101-120000-ghi11223" in content
        assert "75.00" in content
        # High risk should have red color
        assert "red" in content

    def test_export_markdown_with_all_components(self, tmp_path):
        reporter = ExistentialRiskReporter(output_dir=str(tmp_path))
        ext = CivilizationExtinctionForecast(
            extinction_id="REX-EXT-full",
            extinction_scenarios=["AGI risk"],
            extinction_probability=5.0,
            survival_probability=95.0,
        )
        mon = EcosystemMonocultureRisk(
            monoculture_id="REX-MON-full",
            dominant_intelligence_type="transformer",
            diversity_index=0.25,
            monoculture_vulnerability=75.0,
        )
        report = ExistentialRiskReport(
            report_id="REX-full-report",
            extinction_forecast=ext,
            monoculture_risk=mon,
            overall_existential_risk=40.0,
            summary="Full report",
        )
        path = reporter.export_markdown(report)
        content = open(path, encoding="utf-8").read()
        assert "Extinction Forecast" in content
        assert "Ecosystem Monoculture Risk" in content
        assert "AGI risk" in content
        assert "transformer" in content

    def test_export_grafana_json(self, tmp_path):
        reporter = ExistentialRiskReporter(output_dir=str(tmp_path))
        inst = ExistentialGovernanceInstability(
            instability_id="REX-INS-graf",
            instability_index=50.0,
            cascade_risk=25.0,
        )
        report = ExistentialRiskReport(
            report_id="REX-grafana-test",
            instability=inst,
            overall_existential_risk=50.0,
            summary="Grafana test",
        )
        path = reporter.export_grafana_json(report)
        assert path.endswith("-grafana.json")
        with open(path) as f:
            data = json.load(f)
        assert "dashboard" in data
        panels = data["dashboard"]["panels"]
        assert len(panels) >= 1
        panel_titles = [p["title"] for p in panels]
        assert any("Governance Instability" in t for t in panel_titles)
