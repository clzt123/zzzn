"""Unit tests for the Meta Ecosystem subpackage (Phase 10).

Covers: schemas, 7 component engines, singleton engine, and reporter.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
import threading
from datetime import datetime

import pytest

from intelligence.meta_ecosystem.adaptive_transcendence import AdaptiveEcosystemTranscendenceEngine
from intelligence.meta_ecosystem.biodiversity_preservation import IntelligenceBiodiversityPreservationEngine
from intelligence.meta_ecosystem.engine import MetaEcosystemEngine
from intelligence.meta_ecosystem.entropy_resistance import EntropyResistantCoordinationEngine
from intelligence.meta_ecosystem.meta_intelligence import MetaIntelligenceEcosystemAnalyzer
from intelligence.meta_ecosystem.multi_continuum_balancing import MultiContinuumCognitionBalancingEngine
from intelligence.meta_ecosystem.reporter import MetaEcosystemReporter
from intelligence.meta_ecosystem.resilience_propagation import ResilientEcosystemPropagationEngine
from intelligence.meta_ecosystem.schemas import (
    AdaptiveEcosystemTranscendence,
    EntropyResistantCoordination,
    IntelligenceBiodiversityPreservation,
    MetaEcosystemReport,
    MetaIntelligenceEcosystem,
    MultiContinuumCognitionBalancing,
    ResilientEcosystemPropagation,
    SupraCivilizationCognitionExchange,
)
from intelligence.meta_ecosystem.supra_cognition import SupraCivilizationCognitionExchangeEngine


# ---------------------------------------------------------------------------
# Schema tests
# ---------------------------------------------------------------------------

class TestMetaIntelligenceEcosystemSchema:
    """Tests for MetaIntelligenceEcosystem schema."""

    def test_default_instantiation(self):
        model = MetaIntelligenceEcosystem()
        assert model.ecosystem_id.startswith("IME-ECO-")
        assert model.connected_meta_intelligences == 0
        assert model.intelligence_diversity_index == 0.0
        assert model.ecosystem_complexity == 0.0
        assert model.meta_ecosystem_health == 0.0
        assert model.__version__ == "1.0.0"

    def test_custom_values(self):
        model = MetaIntelligenceEcosystem(
            ecosystem_id="IME-ECO-custom01",
            connected_meta_intelligences=42,
            intelligence_diversity_index=0.85,
            ecosystem_complexity=0.72,
            meta_ecosystem_health=0.91,
        )
        assert model.ecosystem_id == "IME-ECO-custom01"
        assert model.connected_meta_intelligences == 42
        assert model.intelligence_diversity_index == 0.85
        assert model.ecosystem_complexity == 0.72
        assert model.meta_ecosystem_health == 0.91


class TestSupraCivilizationCognitionExchangeSchema:
    """Tests for SupraCivilizationCognitionExchange schema."""

    def test_default_instantiation(self):
        model = SupraCivilizationCognitionExchange()
        assert model.exchange_id.startswith("IME-EXC-")
        assert model.participating_civilizations == []
        assert model.cognitive_exchange_volume == 0
        assert model.exchange_coherence == 0.0
        assert model.cross_civilization_insights == 0
        assert model.__version__ == "1.0.0"

    def test_custom_values(self):
        model = SupraCivilizationCognitionExchange(
            exchange_id="IME-EXC-test01",
            participating_civilizations=["Alpha", "Beta"],
            cognitive_exchange_volume=500,
            exchange_coherence=0.88,
            cross_civilization_insights=25,
        )
        assert model.exchange_id == "IME-EXC-test01"
        assert model.participating_civilizations == ["Alpha", "Beta"]
        assert model.cognitive_exchange_volume == 500
        assert model.exchange_coherence == 0.88
        assert model.cross_civilization_insights == 25


class TestAdaptiveEcosystemTranscendenceSchema:
    """Tests for AdaptiveEcosystemTranscendence schema."""

    def test_default_instantiation(self):
        model = AdaptiveEcosystemTranscendence()
        assert model.transcendence_id.startswith("IME-TRN-")
        assert model.adaptation_cycles == 0
        assert model.transcendence_threshold == 0.0
        assert model.adaptation_success_rate == 0.0
        assert model.transcendence_readiness == 0.0

    def test_custom_values(self):
        model = AdaptiveEcosystemTranscendence(
            adaptation_cycles=30,
            transcendence_threshold=0.6,
            adaptation_success_rate=0.75,
        )
        assert model.adaptation_cycles == 30
        assert model.transcendence_threshold == 0.6
        assert model.adaptation_success_rate == 0.75


class TestEntropyResistantCoordinationSchema:
    """Tests for EntropyResistantCoordination schema."""

    def test_default_instantiation(self):
        model = EntropyResistantCoordination()
        assert model.coordination_id.startswith("IME-CRD-")
        assert model.entropy_sources == []
        assert model.resistance_strategies == []
        assert model.current_entropy_level == 0.0
        assert model.coordination_robustness == 0.0

    def test_mutable_defaults_are_distinct(self):
        model1 = EntropyResistantCoordination()
        model2 = EntropyResistantCoordination()
        assert model1.entropy_sources is not model2.entropy_sources
        assert model1.resistance_strategies is not model2.resistance_strategies


class TestIntelligenceBiodiversityPreservationSchema:
    """Tests for IntelligenceBiodiversityPreservation schema."""

    def test_default_instantiation(self):
        model = IntelligenceBiodiversityPreservation()
        assert model.preservation_id.startswith("IME-PRS-")
        assert model.biodiversity_index == 0.0
        assert model.preservation_effectiveness == 0.0
        assert model.__version__ == "1.0.0"

    def test_lists_are_independent(self):
        model1 = IntelligenceBiodiversityPreservation(intelligence_types=["A"])
        model2 = IntelligenceBiodiversityPreservation(intelligence_types=["B"])
        assert model1.intelligence_types == ["A"]
        assert model2.intelligence_types == ["B"]


class TestMultiContinuumCognitionBalancingSchema:
    """Tests for MultiContinuumCognitionBalancing schema."""

    def test_default_instantiation(self):
        model = MultiContinuumCognitionBalancing()
        assert model.balancing_id.startswith("IME-BAL-")
        assert model.continuum_domains == []
        assert model.cognition_load_distribution == 0.0
        assert model.balancing_stability == 0.0
        assert model.cross_continuum_harmony == 0.0

    def test_custom_values(self):
        model = MultiContinuumCognitionBalancing(
            continuum_domains=["physical", "digital"],
            cognition_load_distribution=0.65,
            cross_continuum_harmony=0.78,
        )
        assert model.continuum_domains == ["physical", "digital"]
        assert model.cognition_load_distribution == 0.65
        assert model.cross_continuum_harmony == 0.78


class TestResilientEcosystemPropagationSchema:
    """Tests for ResilientEcosystemPropagation schema."""

    def test_default_instantiation(self):
        model = ResilientEcosystemPropagation()
        assert model.propagation_id.startswith("IME-PRP-")
        assert model.source_ecosystem == ""
        assert model.propagation_targets == []
        assert model.resilience_transfer_rate == 0.0
        assert model.propagation_signature == ""

    def test_custom_values(self):
        model = ResilientEcosystemPropagation(
            source_ecosystem="Eco-Alpha",
            propagation_targets=["Eco-Beta", "Eco-Gamma"],
            resilience_transfer_rate=0.62,
            propagation_signature="abc123",
        )
        assert model.source_ecosystem == "Eco-Alpha"
        assert model.propagation_targets == ["Eco-Beta", "Eco-Gamma"]
        assert model.resilience_transfer_rate == 0.62
        assert model.propagation_signature == "abc123"


class TestMetaEcosystemReportSchema:
    """Tests for MetaEcosystemReport schema."""

    def test_report_id_format(self):
        report = MetaEcosystemReport()
        assert report.report_id.startswith("IME-")
        # Format: IME-YYYYMMDD-HHMMSS-xxxxxxxx
        assert len(report.report_id) == 28  # "IME-" + 8 + "-" + 6 + "-" + 8 = 28
        parts = report.report_id.split("-")
        assert len(parts) == 4
        assert parts[0] == "IME"
        assert len(parts[3]) == 8  # hex suffix

    def test_all_sub_models_optional(self):
        report = MetaEcosystemReport()
        assert report.meta_intelligence is None
        assert report.supra_cognition is None
        assert report.adaptive_transcendence is None
        assert report.entropy_resistance is None
        assert report.biodiversity_preservation is None
        assert report.continuum_balancing is None
        assert report.resilience_propagation is None

    def test_overall_score_float(self):
        report = MetaEcosystemReport(overall_meta_ecosystem_score=0.87)
        assert report.overall_meta_ecosystem_score == 0.87
        assert isinstance(report.overall_meta_ecosystem_score, float)

    def test_generated_at_is_datetime(self):
        report = MetaEcosystemReport()
        assert isinstance(report.generated_at, datetime)

    def test_summary_field(self):
        report = MetaEcosystemReport(summary="All systems nominal.")
        assert report.summary == "All systems nominal."


# ---------------------------------------------------------------------------
# Component engine tests
# ---------------------------------------------------------------------------

class TestMetaIntelligenceEcosystemAnalyzer:
    """Tests for MetaIntelligenceEcosystemAnalyzer."""

    def test_analyze_empty_data(self):
        engine = MetaIntelligenceEcosystemAnalyzer()
        result = engine.analyze(None)
        assert "ecosystem_id" in result
        assert "connected_meta_intelligences" in result
        assert "intelligence_diversity_index" in result
        assert "ecosystem_complexity" in result
        assert "meta_ecosystem_health" in result
        assert result["connected_meta_intelligences"] == 0
        assert 0.0 <= result["meta_ecosystem_health"] <= 1.0

    def test_analyze_with_data(self):
        engine = MetaIntelligenceEcosystemAnalyzer()
        result = engine.analyze({
            "connected_meta_intelligences": 25,
            "intelligence_diversity_index": 0.75,
        })
        assert result["connected_meta_intelligences"] == 25
        assert result["intelligence_diversity_index"] == 0.75
        assert result["meta_ecosystem_health"] > 0

    def test_to_schema(self):
        engine = MetaIntelligenceEcosystemAnalyzer()
        result = engine.analyze({"connected_meta_intelligences": 10})
        schema = engine.to_schema(result)
        assert isinstance(schema, MetaIntelligenceEcosystem)
        assert schema.connected_meta_intelligences == 10


class TestSupraCivilizationCognitionExchangeEngine:
    """Tests for SupraCivilizationCognitionExchangeEngine."""

    def test_exchange_empty_data(self):
        engine = SupraCivilizationCognitionExchangeEngine()
        result = engine.exchange(None)
        assert result["participating_civilizations"] == []
        assert result["cognitive_exchange_volume"] == 0
        assert 0.0 <= result["exchange_coherence"] <= 1.0
        assert "_exchange_hash" in result

    def test_exchange_with_data(self):
        engine = SupraCivilizationCognitionExchangeEngine()
        result = engine.exchange({
            "participating_civilizations": ["Civ-A", "Civ-B", "Civ-C"],
            "cognitive_exchange_volume": 750,
            "cross_civilization_insights": 50,
        })
        assert len(result["participating_civilizations"]) == 3
        assert result["cognitive_exchange_volume"] == 750
        assert result["cross_civilization_insights"] == 50
        assert result["exchange_coherence"] > 0

    def test_exchange_hash_is_sha256(self):
        engine = SupraCivilizationCognitionExchangeEngine()
        result = engine.exchange({
            "participating_civilizations": ["X", "Y"],
            "cognitive_exchange_volume": 100,
            "cross_civilization_insights": 5,
        })
        # Verify it's a valid SHA-256 hex string (64 chars)
        assert len(result["_exchange_hash"]) == 64
        assert all(c in "0123456789abcdef" for c in result["_exchange_hash"])

    def test_exchange_hash_deterministic(self):
        engine = SupraCivilizationCognitionExchangeEngine()
        data = {"exchange_id": "IME-EXC-fixed01", "participating_civilizations": ["A"], "cognitive_exchange_volume": 100, "cross_civilization_insights": 5}
        result1 = engine.exchange(data)
        result2 = engine.exchange(data)
        assert result1["_exchange_hash"] == result2["_exchange_hash"]

    def test_to_schema(self):
        engine = SupraCivilizationCognitionExchangeEngine()
        result = engine.exchange({"participating_civilizations": ["Civ-X"]})
        schema = engine.to_schema(result)
        assert isinstance(schema, SupraCivilizationCognitionExchange)
        assert schema.participating_civilizations == ["Civ-X"]
        # Underscore-prefixed keys should not appear on schema
        assert not hasattr(schema, "_exchange_hash")


class TestAdaptiveEcosystemTranscendenceEngine:
    """Tests for AdaptiveEcosystemTranscendenceEngine."""

    def test_transcend_empty_data(self):
        engine = AdaptiveEcosystemTranscendenceEngine()
        result = engine.transcend(None)
        assert result["adaptation_cycles"] == 0
        assert 0.0 <= result["transcendence_readiness"] <= 1.0

    def test_transcend_with_data(self):
        engine = AdaptiveEcosystemTranscendenceEngine()
        result = engine.transcend({
            "adaptation_cycles": 60,
            "transcendence_threshold": 0.7,
        })
        assert result["adaptation_cycles"] == 60
        assert result["transcendence_readiness"] > 0
        assert result["adaptation_success_rate"] > 0

    def test_to_schema(self):
        engine = AdaptiveEcosystemTranscendenceEngine()
        result = engine.transcend({"adaptation_cycles": 80})
        schema = engine.to_schema(result)
        assert isinstance(schema, AdaptiveEcosystemTranscendence)
        assert schema.adaptation_cycles == 80


class TestEntropyResistantCoordinationEngine:
    """Tests for EntropyResistantCoordinationEngine."""

    def test_coordinate_empty_data(self):
        engine = EntropyResistantCoordinationEngine()
        result = engine.coordinate(None)
        assert result["entropy_sources"] == []
        assert result["resistance_strategies"] == []
        assert 0.0 <= result["coordination_robustness"] <= 1.0

    def test_coordinate_with_data(self):
        engine = EntropyResistantCoordinationEngine()
        result = engine.coordinate({
            "entropy_sources": ["noise", "drift", "decay"],
            "resistance_strategies": ["redundancy", "isolation", "healing"],
            "current_entropy_level": 0.3,
        })
        assert len(result["entropy_sources"]) == 3
        assert len(result["resistance_strategies"]) == 3
        assert result["coordination_robustness"] > 0

    def test_coordinate_entropy_clamped(self):
        engine = EntropyResistantCoordinationEngine()
        result = engine.coordinate({"current_entropy_level": 2.5})
        assert result["current_entropy_level"] <= 1.0


class TestIntelligenceBiodiversityPreservationEngine:
    """Tests for IntelligenceBiodiversityPreservationEngine."""

    def test_preserve_empty_data(self):
        engine = IntelligenceBiodiversityPreservationEngine()
        result = engine.preserve(None)
        assert result["intelligence_types"] == []
        assert result["endangered_types"] == []
        assert result["biodiversity_index"] == 0.0
        assert result["preservation_effectiveness"] == 0.0

    def test_preserve_with_data(self):
        engine = IntelligenceBiodiversityPreservationEngine()
        result = engine.preserve({
            "intelligence_types": ["logical", "creative", "emotional", "spatial"],
            "endangered_types": ["emotional"],
        })
        assert len(result["intelligence_types"]) == 4
        assert result["endangered_types"] == ["emotional"]
        assert result["preservation_effectiveness"] > 0

    def test_to_schema(self):
        engine = IntelligenceBiodiversityPreservationEngine()
        result = engine.preserve({
            "intelligence_types": ["logical", "creative"],
            "endangered_types": ["creative"],
        })
        schema = engine.to_schema(result)
        assert isinstance(schema, IntelligenceBiodiversityPreservation)
        assert schema.intelligence_types == ["logical", "creative"]


class TestMultiContinuumCognitionBalancingEngine:
    """Tests for MultiContinuumCognitionBalancingEngine."""

    def test_balance_empty_data(self):
        engine = MultiContinuumCognitionBalancingEngine()
        result = engine.balance(None)
        assert result["continuum_domains"] == []
        assert 0.0 <= result["cross_continuum_harmony"] <= 1.0

    def test_balance_with_data(self):
        engine = MultiContinuumCognitionBalancingEngine()
        result = engine.balance({
            "continuum_domains": ["quantum", "classical", "relativistic"],
            "cognition_load_distribution": 0.65,
        })
        assert len(result["continuum_domains"]) == 3
        assert result["cognition_load_distribution"] == 0.65
        assert result["balancing_stability"] > 0

    def test_to_schema(self):
        engine = MultiContinuumCognitionBalancingEngine()
        result = engine.balance({"continuum_domains": ["A", "B", "C"]})
        schema = engine.to_schema(result)
        assert isinstance(schema, MultiContinuumCognitionBalancing)
        assert schema.continuum_domains == ["A", "B", "C"]


class TestResilientEcosystemPropagationEngine:
    """Tests for ResilientEcosystemPropagationEngine."""

    def test_propagate_empty_data(self):
        engine = ResilientEcosystemPropagationEngine()
        result = engine.propagate(None)
        assert result["source_ecosystem"] == ""
        assert result["propagation_targets"] == []
        assert "propagation_signature" in result

    def test_propagate_with_data(self):
        engine = ResilientEcosystemPropagationEngine()
        result = engine.propagate({
            "source_ecosystem": "Prime-Eco",
            "propagation_targets": ["Target-1", "Target-2"],
            "resilience_transfer_rate": 0.55,
        })
        assert result["source_ecosystem"] == "Prime-Eco"
        assert result["resilience_transfer_rate"] == 0.55
        assert len(result["propagation_signature"]) == 64

    def test_propagation_signature_is_sha256(self):
        engine = ResilientEcosystemPropagationEngine()
        result = engine.propagate({
            "propagation_id": "IME-PRP-sig01",
            "source_ecosystem": "Eco-Src",
            "propagation_targets": ["Target-1"],
            "resilience_transfer_rate": 0.8,
        })
        # Verify it's a valid SHA-256 hex string
        assert len(result["propagation_signature"]) == 64
        expected = hashlib.sha256(
            b"IME-PRP-sig01:Eco-Src:Target-1:0.8"
        ).hexdigest()
        assert result["propagation_signature"] == expected

    def test_to_schema(self):
        engine = ResilientEcosystemPropagationEngine()
        result = engine.propagate({"source_ecosystem": "Test-Eco"})
        schema = engine.to_schema(result)
        assert isinstance(schema, ResilientEcosystemPropagation)
        assert schema.source_ecosystem == "Test-Eco"


# ---------------------------------------------------------------------------
# Engine singleton tests
# ---------------------------------------------------------------------------

class TestMetaEcosystemEngine:
    """Tests for the MetaEcosystemEngine singleton."""

    def test_singleton_same_instance(self):
        MetaEcosystemEngine.reset_instance()
        engine1 = MetaEcosystemEngine()
        engine2 = MetaEcosystemEngine()
        assert engine1 is engine2

    def test_reset_instance(self):
        MetaEcosystemEngine.reset_instance()
        engine1 = MetaEcosystemEngine()
        MetaEcosystemEngine.reset_instance()
        engine2 = MetaEcosystemEngine()
        assert engine1 is not engine2

    def test_thread_safety_singleton(self):
        MetaEcosystemEngine.reset_instance()
        instances = []

        def get_instance():
            instances.append(MetaEcosystemEngine())

        threads = [threading.Thread(target=get_instance) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        first = instances[0]
        for inst in instances[1:]:
            assert inst is first

    def test_assess_empty_data(self):
        MetaEcosystemEngine.reset_instance()
        engine = MetaEcosystemEngine()
        report = engine.assess(None)
        assert isinstance(report, MetaEcosystemReport)
        assert report.report_id.startswith("IME-")
        assert isinstance(report.generated_at, datetime)
        assert report.meta_intelligence is not None
        assert report.supra_cognition is not None
        assert report.adaptive_transcendence is not None
        assert report.entropy_resistance is not None
        assert report.biodiversity_preservation is not None
        assert report.continuum_balancing is not None
        assert report.resilience_propagation is not None
        assert 0.0 <= report.overall_meta_ecosystem_score <= 1.0
        assert len(report.summary) > 0

    def test_assess_full_data(self):
        MetaEcosystemEngine.reset_instance()
        engine = MetaEcosystemEngine()
        data = {
            "meta_intelligence_data": {"connected_meta_intelligences": 50},
            "supra_cognition_data": {"participating_civilizations": ["A", "B"], "cognitive_exchange_volume": 800},
            "adaptive_transcendence_data": {"adaptation_cycles": 45},
            "entropy_resistance_data": {"entropy_sources": ["drift"], "resistance_strategies": ["snapshots"]},
            "biodiversity_preservation_data": {"intelligence_types": ["logical", "creative", "intuitive"]},
            "continuum_balancing_data": {"continuum_domains": ["quantum", "digital"]},
            "resilience_propagation_data": {"source_ecosystem": "Core", "propagation_targets": ["Edge-1"]},
        }
        report = engine.assess(data)
        assert isinstance(report, MetaEcosystemReport)
        assert report.meta_intelligence is not None
        assert report.meta_intelligence.connected_meta_intelligences == 50
        assert report.supra_cognition is not None
        assert len(report.supra_cognition.participating_civilizations) == 2
        assert report.resilience_propagation is not None
        assert report.resilience_propagation.source_ecosystem == "Core"
        assert report.overall_meta_ecosystem_score > 0

    def test_assess_with_none_data(self):
        MetaEcosystemEngine.reset_instance()
        engine = MetaEcosystemEngine()
        report = engine.assess(None)
        assert report.report_id.startswith("IME-")

    def test_assess_partial_data(self):
        MetaEcosystemEngine.reset_instance()
        engine = MetaEcosystemEngine()
        data = {
            "meta_intelligence_data": {"connected_meta_intelligences": 12},
        }
        report = engine.assess(data)
        assert report.meta_intelligence is not None
        assert report.supra_cognition is not None  # still created with defaults

    def test_report_id_is_unique(self):
        MetaEcosystemEngine.reset_instance()
        engine = MetaEcosystemEngine()
        report1 = engine.assess({})
        report2 = engine.assess({})
        assert report1.report_id != report2.report_id


# ---------------------------------------------------------------------------
# Reporter tests
# ---------------------------------------------------------------------------

class TestMetaEcosystemReporter:
    """Tests for the MetaEcosystemReporter."""

    @pytest.fixture
    def reporter(self):
        return MetaEcosystemReporter()

    @pytest.fixture
    def sample_report(self):
        MetaEcosystemEngine.reset_instance()
        engine = MetaEcosystemEngine()
        return engine.assess({
            "meta_intelligence_data": {"connected_meta_intelligences": 30},
            "supra_cognition_data": {
                "participating_civilizations": ["Alpha", "Beta", "Gamma"],
                "cognitive_exchange_volume": 600,
                "cross_civilization_insights": 30,
            },
            "adaptive_transcendence_data": {"adaptation_cycles": 40},
            "entropy_resistance_data": {
                "entropy_sources": ["noise", "drift"],
                "resistance_strategies": ["checkpointing", "redundancy"],
            },
            "biodiversity_preservation_data": {
                "intelligence_types": ["logical", "creative", "emotional"],
                "endangered_types": ["emotional"],
            },
            "continuum_balancing_data": {"continuum_domains": ["physical", "digital", "quantum"]},
            "resilience_propagation_data": {
                "source_ecosystem": "Main-Eco",
                "propagation_targets": ["Target-1"],
            },
        })

    def test_export_json(self, reporter, sample_report):
        json_str = reporter.export_json(sample_report)
        assert isinstance(json_str, str)
        parsed = json.loads(json_str)
        assert "report_id" in parsed
        assert parsed["report_id"].startswith("IME-")
        assert "overall_meta_ecosystem_score" in parsed
        assert "meta_intelligence" in parsed
        assert parsed["meta_intelligence"]["connected_meta_intelligences"] == 30

    def test_export_markdown(self, reporter, sample_report):
        md = reporter.export_markdown(sample_report)
        assert isinstance(md, str)
        assert "# Meta Ecosystem Report" in md
        assert sample_report.report_id in md
        assert "## Summary" in md
        assert "## Meta Intelligence Ecosystem" in md
        assert "## Supra-Civilization Cognition Exchange" in md
        assert "## Adaptive Ecosystem Transcendence" in md
        assert "## Entropy Resistant Coordination" in md
        assert "## Intelligence Biodiversity Preservation" in md
        assert "## Multi-Continuum Cognition Balancing" in md
        assert "## Resilient Ecosystem Propagation" in md

    def test_export_html(self, reporter, sample_report):
        html = reporter.export_html(sample_report)
        assert isinstance(html, str)
        assert "<!DOCTYPE html>" in html
        assert "<title>Meta Ecosystem Report</title>" in html
        assert sample_report.report_id in html
        assert "Overall Meta Ecosystem Score" in html
        # Verify all sections are present
        assert "Meta Intelligence Ecosystem" in html
        assert "Supra-Civilization Cognition Exchange" in html
        assert "Adaptive Ecosystem Transcendence" in html
        assert "Entropy Resistant Coordination" in html
        assert "Intelligence Biodiversity Preservation" in html
        assert "Multi-Continuum Cognition Balancing" in html
        assert "Resilient Ecosystem Propagation" in html
        # Verify no forbidden pattern: {X.field:.2f if X else 0.0}
        assert "{report.meta_intelligence.meta_ecosystem_health:.2f if report.meta_intelligence else 0.0}" not in html

    def test_export_json_writes_to_file(self, reporter, sample_report):
        json_str = reporter.export_json(sample_report)
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            f.write(json_str)
            tmp_path = f.name
        try:
            with open(tmp_path, "r") as f:
                content = f.read()
            parsed = json.loads(content)
            assert parsed["report_id"] == sample_report.report_id
        finally:
            os.unlink(tmp_path)

    def test_export_html_with_optional_none(self, reporter):
        report = MetaEcosystemReport(
            overall_meta_ecosystem_score=0.5,
            summary="Partial report.",
        )
        html = reporter.export_html(report)
        assert "No data available." in html
        # Verify safe formatting pattern is used
        assert "{report.meta_intelligence.meta_ecosystem_health" not in html

    def test_export_markdown_with_none_components(self, reporter):
        report = MetaEcosystemReport(
            overall_meta_ecosystem_score=0.3,
            summary="Sparse.",
        )
        md = reporter.export_markdown(report)
        assert "Sparse." in md
        # None components should not appear in markdown
        assert "## Meta Intelligence Ecosystem" not in md

    def test_html_safe_formatting_no_inline_conditionals(self, reporter, sample_report):
        """Rule: NEVER use {X.field:.2f if X else 0.0}. Use {(X.field if X else 0.0):.2f}."""
        html = reporter.export_html(sample_report)
        # This pattern matches f-string expressions like {x.y:.2f if ...}
        forbidden = re.compile(r'\{[^}]*\.[a-zA-Z_][a-zA-Z0-9_]*:\.\d+f\s+if\s+')
        matches = forbidden.findall(html)
        assert len(matches) == 0, f"Found forbidden inline conditional formatting: {matches}"
