"""tests/unit/test_transcendent_risk.py — unit tests for risk/transcendent subpackage"""

from __future__ import annotations

import json
import threading
import uuid
from datetime import datetime

import pytest

from risk.transcendent.schemas import (
    TranscendentCollapsePrediction,
    IrreversibleGovernanceEntropy,
    MetaEcosystemInstabilityForecast,
    SupraIntelligenceFragmentation,
    ConstitutionalExtinctionRisk,
    ExistentialContinuityScore,
    CivilizationSurvivabilityForecast,
    TranscendentRiskReport,
)
from risk.transcendent.collapse_predictor import TranscendentCollapsePredictionEngine
from risk.transcendent.entropy_detector import IrreversibleGovernanceEntropyDetector
from risk.transcendent.instability_forecaster import MetaEcosystemInstabilityForecaster
from risk.transcendent.fragmentation_analyzer import SupraIntelligenceFragmentationAnalyzer
from risk.transcendent.extinction_risk import ConstitutionalExtinctionRiskAnalyzer
from risk.transcendent.existential_scoring import ExistentialContinuityScorer
from risk.transcendent.survivability_forecaster import CivilizationSurvivabilityForecaster
from risk.transcendent.engine import TranscendentRiskEngine
from risk.transcendent.reporter import TranscendentRiskReporter


# ---------------------------------------------------------------------------
# Schema tests — 8 models
# ---------------------------------------------------------------------------


class TestTranscendentCollapsePrediction:
    """Tests for TranscendentCollapsePrediction schema."""

    def test_creation_with_defaults(self):
        pred = TranscendentCollapsePrediction(
            collapse_id=f"RTX-CLP-{uuid.uuid4().hex[:8]}",
        )
        assert pred.collapse_indicators == []
        assert pred.collapse_probability == 0.0
        assert pred.collapse_horizon_years == 100.0
        assert pred.early_warning_count == 0

    def test_creation_with_data(self):
        pred = TranscendentCollapsePrediction(
            collapse_id="RTX-CLP-abc12345",
            collapse_indicators=["signal degradation", "coherence loss"],
            collapse_probability=55.0,
            collapse_horizon_years=42.5,
            early_warning_count=8,
        )
        assert len(pred.collapse_indicators) == 2
        assert pred.collapse_probability == 55.0
        assert pred.collapse_horizon_years == 42.5
        assert pred.early_warning_count == 8

    def test_version_is_string(self):
        pred = TranscendentCollapsePrediction(
            collapse_id="RTX-CLP-vtest",
        )
        assert pred.__version__ == "1.0.0"

    def test_id_prefix(self):
        pred = TranscendentCollapsePrediction(
            collapse_id="RTX-CLP-custom-id",
        )
        assert pred.collapse_id.startswith("RTX-CLP")


class TestIrreversibleGovernanceEntropy:
    """Tests for IrreversibleGovernanceEntropy schema."""

    def test_creation_with_defaults(self):
        ent = IrreversibleGovernanceEntropy(
            entropy_id=f"RTX-ENT-{uuid.uuid4().hex[:8]}",
        )
        assert ent.entropy_sources == []
        assert ent.entropy_accumulation_rate == 0.0
        assert ent.irreversibility_ratio == 0.0
        assert isinstance(ent.entropy_detected_at, datetime)

    def test_creation_with_data(self):
        ent = IrreversibleGovernanceEntropy(
            entropy_id="RTX-ENT-def67890",
            entropy_sources=["policy drift", "regulatory fade"],
            entropy_accumulation_rate=42.5,
            irreversibility_ratio=0.65,
        )
        assert len(ent.entropy_sources) == 2
        assert ent.entropy_accumulation_rate == 42.5
        assert ent.irreversibility_ratio == 0.65

    def test_version(self):
        ent = IrreversibleGovernanceEntropy(
            entropy_id="RTX-ENT-vtest",
        )
        assert ent.__version__ == "1.0.0"


class TestMetaEcosystemInstabilityForecast:
    """Tests for MetaEcosystemInstabilityForecast schema."""

    def test_creation_with_defaults(self):
        ins = MetaEcosystemInstabilityForecast(
            forecast_id=f"RTX-MIF-{uuid.uuid4().hex[:8]}",
        )
        assert ins.instability_drivers == []
        assert ins.instability_index == 0.0
        assert ins.forecast_horizon_months == 24.0
        assert ins.stability_margin == 100.0

    def test_creation_with_data(self):
        ins = MetaEcosystemInstabilityForecast(
            forecast_id="RTX-MIF-instest",
            instability_drivers=["domain collapse", "resource depletion"],
            instability_index=67.5,
            forecast_horizon_months=8.0,
            stability_margin=32.5,
        )
        assert ins.instability_index == 67.5
        assert ins.stability_margin == 32.5

    def test_version(self):
        ins = MetaEcosystemInstabilityForecast(
            forecast_id="RTX-MIF-vtest",
        )
        assert ins.__version__ == "1.0.0"


class TestSupraIntelligenceFragmentation:
    """Tests for SupraIntelligenceFragmentation schema."""

    def test_creation_with_defaults(self):
        frg = SupraIntelligenceFragmentation(
            fragmentation_id=f"RTX-FRG-{uuid.uuid4().hex[:8]}",
        )
        assert frg.fragmented_domains == []
        assert frg.fragmentation_severity == 0.0
        assert frg.reintegration_possible is True
        assert frg.fragmentation_signature == ""

    def test_creation_with_data(self):
        frg = SupraIntelligenceFragmentation(
            fragmentation_id="RTX-FRG-frgtest",
            fragmented_domains=["governance", "intelligence", "security"],
            fragmentation_severity=78.0,
            reintegration_possible=False,
            fragmentation_signature="abc123def4567890",
        )
        assert len(frg.fragmented_domains) == 3
        assert frg.fragmentation_severity == 78.0
        assert frg.reintegration_possible is False

    def test_version(self):
        frg = SupraIntelligenceFragmentation(
            fragmentation_id="RTX-FRG-vtest",
        )
        assert frg.__version__ == "1.0.0"


class TestConstitutionalExtinctionRisk:
    """Tests for ConstitutionalExtinctionRisk schema."""

    def test_creation_with_defaults(self):
        ext = ConstitutionalExtinctionRisk(
            extinction_id=f"RTX-EXT-{uuid.uuid4().hex[:8]}",
        )
        assert ext.extinction_scenarios == []
        assert ext.extinction_probability == 0.0
        assert ext.survival_horizon_years == 500.0
        assert ext.mitigation_effectiveness == 0.0

    def test_creation_with_data(self):
        ext = ConstitutionalExtinctionRisk(
            extinction_id="RTX-EXT-exttest",
            extinction_scenarios=["AGI takeover", "cosmic event"],
            extinction_probability=15.0,
            survival_horizon_years=425.0,
            mitigation_effectiveness=67.5,
        )
        assert ext.extinction_probability == 15.0
        assert ext.mitigation_effectiveness == 67.5

    def test_version(self):
        ext = ConstitutionalExtinctionRisk(
            extinction_id="RTX-EXT-vtest",
        )
        assert ext.__version__ == "1.0.0"


class TestExistentialContinuityScore:
    """Tests for ExistentialContinuityScore schema."""

    def test_creation_with_defaults(self):
        cnt = ExistentialContinuityScore(
            continuity_id=f"RTX-CNT-{uuid.uuid4().hex[:8]}",
        )
        assert cnt.resilience_capacity == 0.0
        assert cnt.adaptation_potential == 0.0
        assert cnt.governance_endurance == 0.0
        assert cnt.overall_existential_score == 0.0

    def test_creation_with_data(self):
        cnt = ExistentialContinuityScore(
            continuity_id="RTX-CNT-cnttest",
            resilience_capacity=72.0,
            adaptation_potential=68.0,
            governance_endurance=75.0,
            overall_existential_score=71.5,
        )
        assert cnt.resilience_capacity == 72.0
        assert cnt.overall_existential_score == 71.5

    def test_version(self):
        cnt = ExistentialContinuityScore(
            continuity_id="RTX-CNT-vtest",
        )
        assert cnt.__version__ == "1.0.0"


class TestCivilizationSurvivabilityForecast:
    """Tests for CivilizationSurvivabilityForecast schema."""

    def test_creation_with_defaults(self):
        sur = CivilizationSurvivabilityForecast(
            survivability_id=f"RTX-SUV-{uuid.uuid4().hex[:8]}",
        )
        assert sur.survivability_factors == []
        assert sur.survivability_index == 0.0
        assert sur.long_term_trajectory == "stable"
        assert sur.forecast_confidence == 50.0

    def test_creation_with_data(self):
        sur = CivilizationSurvivabilityForecast(
            survivability_id="RTX-SUV-surtest",
            survivability_factors=["adaptability", "resource diversity"],
            survivability_index=82.0,
            long_term_trajectory="ascending",
            forecast_confidence=75.0,
        )
        assert sur.survivability_index == 82.0
        assert sur.long_term_trajectory == "ascending"
        assert sur.forecast_confidence == 75.0

    def test_version(self):
        sur = CivilizationSurvivabilityForecast(
            survivability_id="RTX-SUV-vtest",
        )
        assert sur.__version__ == "1.0.0"


class TestTranscendentRiskReport:
    """Tests for TranscendentRiskReport schema."""

    def test_empty_report(self):
        report = TranscendentRiskReport(
            report_id="RTX-20260101-TEST",
        )
        assert report.overall_transcendent_risk == 0.0
        assert report.summary == ""
        assert report.collapse_prediction is None
        assert report.governance_entropy is None
        assert report.instability_forecast is None

    def test_report_with_components(self):
        clp = TranscendentCollapsePrediction(
            collapse_id="RTX-CLP-rpt001",
            collapse_probability=45.0,
        )
        report = TranscendentRiskReport(
            report_id="RTX-20260101-RPT",
            collapse_prediction=clp,
            overall_transcendent_risk=45.0,
            summary="Test summary",
        )
        assert report.collapse_prediction is not None
        assert report.collapse_prediction.collapse_probability == 45.0
        assert report.summary == "Test summary"

    def test_report_id_format(self):
        report = TranscendentRiskReport(report_id="RTX-20260101-120000-abcdef12")
        assert report.report_id.startswith("RTX-")

    def test_version(self):
        report = TranscendentRiskReport(report_id="RTX-vtest")
        assert report.__version__ == "1.0.0"


# ---------------------------------------------------------------------------
# Component tests — 7 components
# ---------------------------------------------------------------------------


class TestCollapsePredictionEngine:
    """Tests for TranscendentCollapsePredictionEngine."""

    def test_empty_data(self):
        engine = TranscendentCollapsePredictionEngine()
        result = engine.predict({})
        assert result["collapse_indicators"] == []
        assert result["collapse_probability"] == 0.0
        assert result["collapse_horizon_years"] >= 0.0
        assert result["early_warning_count"] >= 0

    def test_with_indicators(self):
        engine = TranscendentCollapsePredictionEngine()
        result = engine.predict({
            "indicators": ["coherence decay", "signal loss"],
            "base_probability": 20.0,
        })
        assert len(result["collapse_indicators"]) == 2
        assert result["collapse_probability"] > 20.0
        assert result["early_warning_count"] >= 2

    def test_horizon_shortens_with_high_risk(self):
        engine = TranscendentCollapsePredictionEngine()
        result_low = engine.predict({"indicators": ["minor"], "base_probability": 5.0})
        result_high = engine.predict({"indicators": ["crisis"] * 15, "base_probability": 60.0})
        assert result_high["collapse_horizon_years"] < result_low["collapse_horizon_years"]

    def test_to_schema(self):
        engine = TranscendentCollapsePredictionEngine()
        result = engine.predict({"indicators": ["test"]})
        schema = engine.to_schema(result)
        assert isinstance(schema, TranscendentCollapsePrediction)
        assert schema.collapse_id.startswith("RTX-CLP-")


class TestEntropyDetector:
    """Tests for IrreversibleGovernanceEntropyDetector."""

    def test_empty_data(self):
        detector = IrreversibleGovernanceEntropyDetector()
        result = detector.detect({})
        assert result["entropy_sources"] == []
        assert result["entropy_accumulation_rate"] == 0.0
        assert result["irreversibility_ratio"] == 0.0
        assert isinstance(result["entropy_detected_at"], datetime)

    def test_with_sources(self):
        detector = IrreversibleGovernanceEntropyDetector()
        result = detector.detect({
            "sources": ["policy decay", "institutional memory loss"],
            "base_rate": 25.0,
        })
        assert len(result["entropy_sources"]) == 2
        assert result["entropy_accumulation_rate"] > 0.0

    def test_irreversibility_scales_with_rate(self):
        detector = IrreversibleGovernanceEntropyDetector()
        result_high = detector.detect({
            "sources": ["rapid drift"] * 10,
            "base_rate": 50.0,
        })
        assert result_high["irreversibility_ratio"] > 0.0

    def test_to_schema(self):
        detector = IrreversibleGovernanceEntropyDetector()
        result = detector.detect({"sources": ["test"]})
        schema = detector.to_schema(result)
        assert isinstance(schema, IrreversibleGovernanceEntropy)
        assert schema.entropy_id.startswith("RTX-ENT-")


class TestInstabilityForecaster:
    """Tests for MetaEcosystemInstabilityForecaster."""

    def test_empty_data(self):
        forecaster = MetaEcosystemInstabilityForecaster()
        result = forecaster.forecast({})
        assert result["instability_drivers"] == []
        assert result["instability_index"] == 0.0
        assert result["stability_margin"] >= 0.0

    def test_with_drivers(self):
        forecaster = MetaEcosystemInstabilityForecaster()
        result = forecaster.forecast({
            "drivers": ["domain collapse", "resource depletion"],
            "base_index": 15.0,
        })
        assert len(result["instability_drivers"]) == 2
        assert result["instability_index"] > 15.0

    def test_stability_margin_decreases_with_instability(self):
        forecaster = MetaEcosystemInstabilityForecaster()
        result_low = forecaster.forecast({"drivers": ["minor"]})
        result_high = forecaster.forecast({"drivers": ["crisis"] * 10, "base_index": 40.0})
        assert result_high["stability_margin"] < result_low["stability_margin"]

    def test_to_schema(self):
        forecaster = MetaEcosystemInstabilityForecaster()
        result = forecaster.forecast({"drivers": ["test"]})
        schema = forecaster.to_schema(result)
        assert isinstance(schema, MetaEcosystemInstabilityForecast)
        assert schema.forecast_id.startswith("RTX-MIF-")


class TestFragmentationAnalyzer:
    """Tests for SupraIntelligenceFragmentationAnalyzer."""

    def test_empty_data(self):
        analyzer = SupraIntelligenceFragmentationAnalyzer()
        result = analyzer.analyze({})
        assert result["fragmented_domains"] == []
        assert result["fragmentation_severity"] == 0.0
        assert result["reintegration_possible"] is True
        assert result["fragmentation_signature"] == "none"

    def test_with_domains(self):
        analyzer = SupraIntelligenceFragmentationAnalyzer()
        result = analyzer.analyze({
            "domains": ["governance", "intelligence", "security"],
            "base_severity": 20.0,
        })
        assert len(result["fragmented_domains"]) == 3
        assert result["fragmentation_severity"] > 20.0
        assert result["fragmentation_signature"] != "none"

    def test_reintegration_impossible_for_high_severity(self):
        analyzer = SupraIntelligenceFragmentationAnalyzer()
        result = analyzer.analyze({
            "domains": [f"domain_{i}" for i in range(20)],
            "base_severity": 60.0,
        })
        assert result["reintegration_possible"] is False

    def test_to_schema(self):
        analyzer = SupraIntelligenceFragmentationAnalyzer()
        result = analyzer.analyze({"domains": ["test_domain"]})
        schema = analyzer.to_schema(result)
        assert isinstance(schema, SupraIntelligenceFragmentation)
        assert schema.fragmentation_id.startswith("RTX-FRG-")


class TestExtinctionRiskAnalyzer:
    """Tests for ConstitutionalExtinctionRiskAnalyzer."""

    def test_empty_data(self):
        analyzer = ConstitutionalExtinctionRiskAnalyzer()
        result = analyzer.analyze({})
        assert result["extinction_scenarios"] == []
        assert result["extinction_probability"] == 0.0
        assert result["survival_horizon_years"] >= 0.0

    def test_with_scenarios(self):
        analyzer = ConstitutionalExtinctionRiskAnalyzer()
        result = analyzer.analyze({
            "scenarios": ["AGI takeover", "cosmic event"],
            "base_probability": 10.0,
        })
        assert len(result["extinction_scenarios"]) == 2
        assert result["extinction_probability"] > 10.0

    def test_survival_horizon_decreases_with_probability(self):
        analyzer = ConstitutionalExtinctionRiskAnalyzer()
        result_low = analyzer.analyze({"scenarios": ["minor"], "base_probability": 2.0})
        result_high = analyzer.analyze({"scenarios": ["catastrophe"] * 10, "base_probability": 50.0})
        assert result_high["survival_horizon_years"] < result_low["survival_horizon_years"]

    def test_to_schema(self):
        analyzer = ConstitutionalExtinctionRiskAnalyzer()
        result = analyzer.analyze({"scenarios": ["test"]})
        schema = analyzer.to_schema(result)
        assert isinstance(schema, ConstitutionalExtinctionRisk)
        assert schema.extinction_id.startswith("RTX-EXT-")


class TestExistentialScorer:
    """Tests for ExistentialContinuityScorer."""

    def test_empty_data(self):
        scorer = ExistentialContinuityScorer()
        result = scorer.score({})
        assert result["resilience_capacity"] == 50.0
        assert result["adaptation_potential"] == 50.0
        assert result["governance_endurance"] == 50.0
        assert result["overall_existential_score"] > 0.0

    def test_custom_scores(self):
        scorer = ExistentialContinuityScorer()
        result = scorer.score({
            "resilience_capacity": 80.0,
            "adaptation_potential": 70.0,
            "governance_endurance": 90.0,
        })
        assert result["resilience_capacity"] == 80.0
        assert result["overall_existential_score"] > 70.0

    def test_stress_penalty(self):
        scorer = ExistentialContinuityScorer()
        result_no_stress = scorer.score({
            "resilience_capacity": 80.0,
            "adaptation_potential": 80.0,
            "governance_endurance": 80.0,
        })
        result_with_stress = scorer.score({
            "resilience_capacity": 80.0,
            "adaptation_potential": 80.0,
            "governance_endurance": 80.0,
            "stress_factors": ["war", "famine", "pandemic"],
        })
        assert result_with_stress["overall_existential_score"] < result_no_stress["overall_existential_score"]

    def test_to_schema(self):
        scorer = ExistentialContinuityScorer()
        result = scorer.score({})
        schema = scorer.to_schema(result)
        assert isinstance(schema, ExistentialContinuityScore)
        assert schema.continuity_id.startswith("RTX-CNT-")


class TestSurvivabilityForecaster:
    """Tests for CivilizationSurvivabilityForecaster."""

    def test_empty_data(self):
        forecaster = CivilizationSurvivabilityForecaster()
        result = forecaster.forecast({})
        assert result["survivability_factors"] == []
        assert result["survivability_index"] == 50.0
        assert result["long_term_trajectory"] == "stable"
        assert result["forecast_confidence"] >= 0.0

    def test_with_factors(self):
        forecaster = CivilizationSurvivabilityForecaster()
        result = forecaster.forecast({
            "factors": ["adaptability", "resource diversity", "governance strength"],
            "base_index": 30.0,
        })
        assert len(result["survivability_factors"]) == 3
        assert result["survivability_index"] > 30.0

    def test_trajectory_for_high_survivability(self):
        forecaster = CivilizationSurvivabilityForecaster()
        result = forecaster.forecast({
            "factors": ["strength"] * 20,
            "base_index": 80.0,
        })
        assert result["long_term_trajectory"] == "ascending"

    def test_trajectory_for_low_survivability(self):
        forecaster = CivilizationSurvivabilityForecaster()
        result = forecaster.forecast({"base_index": 10.0})
        assert result["long_term_trajectory"] == "collapsing"

    def test_to_schema(self):
        forecaster = CivilizationSurvivabilityForecaster()
        result = forecaster.forecast({"factors": ["test"]})
        schema = forecaster.to_schema(result)
        assert isinstance(schema, CivilizationSurvivabilityForecast)
        assert schema.survivability_id.startswith("RTX-SUV-")


# ---------------------------------------------------------------------------
# Engine tests
# ---------------------------------------------------------------------------


class TestTranscendentRiskEngine:
    """Tests for TranscendentRiskEngine singleton."""

    def setup_method(self):
        TranscendentRiskEngine.reset_instance()

    def teardown_method(self):
        TranscendentRiskEngine.reset_instance()

    def test_singleton_returns_same_instance(self):
        e1 = TranscendentRiskEngine.get_instance()
        e2 = TranscendentRiskEngine.get_instance()
        assert e1 is e2

    def test_reset_instance_creates_new(self):
        e1 = TranscendentRiskEngine.get_instance()
        TranscendentRiskEngine.reset_instance()
        e2 = TranscendentRiskEngine.get_instance()
        assert e1 is not e2

    def test_thread_safety(self):
        instances: list = []

        def get_instance():
            instances.append(TranscendentRiskEngine.get_instance())

        threads = [threading.Thread(target=get_instance) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        base = instances[0]
        assert all(inst is base for inst in instances)

    def test_assess_empty_data(self):
        engine = TranscendentRiskEngine.get_instance()
        report = engine.assess({})
        assert isinstance(report, TranscendentRiskReport)
        assert report.overall_transcendent_risk == 0.0
        assert report.summary == "No data available"
        assert report.collapse_prediction is None

    def test_assess_full_data(self):
        engine = TranscendentRiskEngine.get_instance()
        data = {
            "collapse_data": {"indicators": ["indicator 1"]},
            "entropy_data": {"sources": ["entropy src"], "base_rate": 15.0},
            "instability_data": {"drivers": ["driver A"], "base_index": 20.0},
            "fragmentation_data": {"domains": ["governance", "intelligence"], "base_severity": 10.0},
            "extinction_data": {"scenarios": ["scenario X"], "base_probability": 5.0},
            "continuity_data": {"resilience_capacity": 70.0, "adaptation_potential": 65.0, "governance_endurance": 80.0},
            "survivability_data": {"factors": ["factor 1"], "base_index": 55.0},
        }
        report = engine.assess(data)
        assert report.collapse_prediction is not None
        assert report.governance_entropy is not None
        assert report.instability_forecast is not None
        assert report.fragmentation is not None
        assert report.extinction_risk is not None
        assert report.continuity_score is not None
        assert report.survivability_forecast is not None
        assert report.overall_transcendent_risk > 0.0
        assert len(report.summary) > 0

    def test_report_id_format(self):
        engine = TranscendentRiskEngine.get_instance()
        report = engine.assess({})
        assert report.report_id.startswith("RTX-")
        parts = report.report_id.split("-")
        assert len(parts) >= 4  # RTX-YYYYMMDD-HHMMSS-hash

    def test_report_id_uniqueness(self):
        engine = TranscendentRiskEngine.get_instance()
        report1 = engine.assess({})
        report2 = engine.assess({})
        assert report1.report_id != report2.report_id


# ---------------------------------------------------------------------------
# Reporter tests
# ---------------------------------------------------------------------------


class TestTranscendentRiskReporter:
    """Tests for TranscendentRiskReporter."""

    def test_export_json(self, tmp_path):
        reporter = TranscendentRiskReporter(output_dir=str(tmp_path))
        report = TranscendentRiskReport(
            report_id="RTX-20260101-120000-abc12345",
            overall_transcendent_risk=42.5,
            summary="Test report",
        )
        path = reporter.export_json(report)
        assert path.endswith(".json")
        with open(path) as f:
            data = json.load(f)
        assert data["report_id"] == "RTX-20260101-120000-abc12345"
        assert data["overall_transcendent_risk"] == 42.5

    def test_export_markdown(self, tmp_path):
        reporter = TranscendentRiskReporter(output_dir=str(tmp_path))
        clp = TranscendentCollapsePrediction(
            collapse_id="RTX-CLP-mdtest",
            collapse_probability=30.0,
            collapse_indicators=["test indicator"],
        )
        report = TranscendentRiskReport(
            report_id="RTX-20260101-120000-def67890",
            collapse_prediction=clp,
            overall_transcendent_risk=30.0,
            summary="MD test",
        )
        path = reporter.export_markdown(report)
        assert path.endswith(".md")
        content = open(path, encoding="utf-8").read()
        assert "RTX-20260101-120000-def67890" in content
        assert "Transcendent Collapse Prediction" in content

    def test_export_html(self, tmp_path):
        reporter = TranscendentRiskReporter(output_dir=str(tmp_path))
        report = TranscendentRiskReport(
            report_id="RTX-20260101-120000-ghi11223",
            overall_transcendent_risk=75.0,
            summary="HTML test",
        )
        path = reporter.export_html(report)
        assert path.endswith(".html")
        content = open(path, encoding="utf-8").read()
        assert "<!DOCTYPE html>" in content
        assert "RTX-20260101-120000-ghi11223" in content
        assert "75.00" in content
        # High risk should have red color
        assert "red" in content

    def test_export_markdown_with_all_components(self, tmp_path):
        reporter = TranscendentRiskReporter(output_dir=str(tmp_path))
        ext = ConstitutionalExtinctionRisk(
            extinction_id="RTX-EXT-full",
            extinction_scenarios=["AGI risk"],
            extinction_probability=5.0,
        )
        frg = SupraIntelligenceFragmentation(
            fragmentation_id="RTX-FRG-full",
            fragmented_domains=["governance", "intelligence"],
            fragmentation_severity=55.0,
        )
        report = TranscendentRiskReport(
            report_id="RTX-full-report",
            extinction_risk=ext,
            fragmentation=frg,
            overall_transcendent_risk=40.0,
            summary="Full report",
        )
        path = reporter.export_markdown(report)
        content = open(path, encoding="utf-8").read()
        assert "Constitutional Extinction Risk" in content
        assert "Supra-Intelligence Fragmentation" in content
        assert "AGI risk" in content

    def test_export_html_with_entropy(self, tmp_path):
        reporter = TranscendentRiskReporter(output_dir=str(tmp_path))
        ent = IrreversibleGovernanceEntropy(
            entropy_id="RTX-ENT-html",
            entropy_sources=["source A", "source B"],
            entropy_accumulation_rate=60.0,
            irreversibility_ratio=0.75,
        )
        report = TranscendentRiskReport(
            report_id="RTX-html-entropy-test",
            governance_entropy=ent,
            overall_transcendent_risk=60.0,
            summary="Entropy test",
        )
        path = reporter.export_html(report)
        content = open(path, encoding="utf-8").read()
        assert "Irreversible Governance Entropy" in content
        assert "source A" in content
        # Medium-high risk should be orange
        assert "orange" in content

    def test_output_dir_created(self, tmp_path):
        output_dir = tmp_path / "nested" / "reports"
        reporter = TranscendentRiskReporter(output_dir=str(output_dir))
        report = TranscendentRiskReport(
            report_id="RTX-dir-test",
        )
        path = reporter.export_json(report)
        assert output_dir.exists()
        assert path.endswith(".json")

    def test_export_grafana_json(self, tmp_path):
        reporter = TranscendentRiskReporter(output_dir=str(tmp_path))
        ext = ConstitutionalExtinctionRisk(
            extinction_id="RTX-EXT-grafana",
            extinction_scenarios=["AGI risk", "cosmic event"],
            extinction_probability=15.0,
            survival_horizon_years=425.0,
            mitigation_effectiveness=67.5,
        )
        frg = SupraIntelligenceFragmentation(
            fragmentation_id="RTX-FRG-grafana",
            fragmented_domains=["governance", "security"],
            fragmentation_severity=55.0,
            reintegration_possible=True,
            fragmentation_signature="abc123def4567890",
        )
        report = TranscendentRiskReport(
            report_id="RTX-20260101-120000-grafana",
            extinction_risk=ext,
            fragmentation=frg,
            overall_transcendent_risk=42.5,
            summary="Grafana test report",
        )
        path = reporter.export_grafana_json(report)
        assert path.endswith("-grafana.json")
        with open(path) as f:
            data = json.load(f)
        assert "dashboard" in data
        dashboard = data["dashboard"]
        assert "title" in dashboard
        assert "panels" in dashboard
        assert isinstance(dashboard["panels"], list)
        # Should have overall + extinction + fragmentation = 3 panels
        assert len(dashboard["panels"]) == 3
        # Check panel titles
        panel_titles = [p["title"] for p in dashboard["panels"]]
        assert "Overall Transcendent Risk" in panel_titles
        assert "Extinction Risk" in panel_titles
        assert "Fragmentation" in panel_titles

    def test_export_grafana_json_with_filename(self, tmp_path):
        reporter = TranscendentRiskReporter(output_dir=str(tmp_path))
        report = TranscendentRiskReport(
            report_id="RTX-grafana-filename-test",
            overall_transcendent_risk=33.0,
            summary="Custom filename test",
        )
        path = reporter.export_grafana_json(report, filename="custom-dashboard.json")
        assert path.endswith("custom-dashboard.json")
        with open(path) as f:
            data = json.load(f)
        assert "dashboard" in data

    def test_reporter_default_output_dir(self, tmp_path, monkeypatch):
        import os as _os_module

        monkeypatch.chdir(tmp_path)
        reporter = TranscendentRiskReporter()
        report = TranscendentRiskReport(
            report_id="RTX-default-dir-test",
        )
        path = reporter.export_json(report)
        assert _os_module.path.exists(path)

    def test_reporter_none_output_dir(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        reporter = TranscendentRiskReporter(output_dir=None)
        report = TranscendentRiskReport(
            report_id="RTX-none-dir-test",
        )
        path = reporter.export_json(report)
        from pathlib import Path as _PathLibPath

        assert _PathLibPath(path).exists()

    def test_export_json_with_filename(self, tmp_path):
        reporter = TranscendentRiskReporter(output_dir=str(tmp_path))
        report = TranscendentRiskReport(
            report_id="RTX-filename-test",
            overall_transcendent_risk=50.0,
            summary="Filename test",
        )
        path = reporter.export_json(report, filename="custom-report.json")
        assert path.endswith("custom-report.json")
        with open(path) as f:
            data = json.load(f)
        assert data["report_id"] == "RTX-filename-test"

    def test_export_markdown_with_filename(self, tmp_path):
        reporter = TranscendentRiskReporter(output_dir=str(tmp_path))
        report = TranscendentRiskReport(
            report_id="RTX-md-filename",
            summary="MD filename test",
        )
        path = reporter.export_markdown(report, filename="custom-report.md")
        assert path.endswith("custom-report.md")
        content = open(path, encoding="utf-8").read()
        assert "RTX-md-filename" in content

    def test_export_html_with_filename(self, tmp_path):
        reporter = TranscendentRiskReporter(output_dir=str(tmp_path))
        report = TranscendentRiskReport(
            report_id="RTX-html-filename",
            overall_transcendent_risk=25.0,
            summary="HTML filename test",
        )
        path = reporter.export_html(report, filename="custom-report.html")
        assert path.endswith("custom-report.html")
        content = open(path, encoding="utf-8").read()
        assert "<!DOCTYPE html>" in content
        assert "RTX-html-filename" in content
