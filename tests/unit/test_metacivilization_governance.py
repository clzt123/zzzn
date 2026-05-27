from __future__ import annotations

import json
import os
import sys
import tempfile
import threading
import uuid
from datetime import datetime
from pathlib import Path

import pytest

# Ensure the package is importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "metacivilization" / ".."))

from metacivilization.governance.schemas import (
    AutonomousGovernanceTranscendence,
    CivilizationCoherenceScore,
    ContinuityPreservingGovernanceInheritance,
    ImmutableMetaGovernanceLedger,
    MetaCivilizationGovernanceReport,
    MetaGovernanceLattice,
    SovereignCivilizationHarmonization,
    TranscendentTreatyOrchestration,
)
from metacivilization.governance.meta_governance_lattice import MetaGovernanceLatticeBuilder
from metacivilization.governance.transcendent_treaty import TranscendentTreatyOrchestrationEngine
from metacivilization.governance.civilization_harmonizer import SovereignCivilizationHarmonizationEngine
from metacivilization.governance.governance_inheritance import ContinuityPreservingGovernanceInheritanceEngine
from metacivilization.governance.governance_transcendence import AutonomousGovernanceTranscendenceEngine
from metacivilization.governance.meta_ledger import ImmutableMetaGovernanceLedgerEngine
from metacivilization.governance.coherence_scorer import CivilizationCoherenceScorer
from metacivilization.governance.engine import MetaCivilizationGovernanceEngine
from metacivilization.governance.reporter import MetaCivilizationGovernanceReporter


# ============================================================
# Schema Tests (8 models)
# ============================================================


class TestMetaGovernanceLatticeSchema:
    """Tests for MetaGovernanceLattice Pydantic model."""

    def test_default_construction(self):
        model = MetaGovernanceLattice()
        assert model.lattice_id.startswith("MCG-GOVLAT-")
        assert model.governance_dimensions == []
        assert model.lattice_nodes == 0
        assert model.cross_linkage_density == 0.0
        assert model.lattice_stability == 0.0

    def test_custom_values(self):
        model = MetaGovernanceLattice(
            governance_dimensions=["ethical", "structural"],
            lattice_nodes=12,
            cross_linkage_density=0.75,
            lattice_stability=0.88,
        )
        assert model.governance_dimensions == ["ethical", "structural"]
        assert model.lattice_nodes == 12
        assert model.cross_linkage_density == 0.75
        assert model.lattice_stability == 0.88

    def test_version_is_class_attribute(self):
        model = MetaGovernanceLattice()
        assert model.__version__ == "1.0.0"


class TestTranscendentTreatyOrchestrationSchema:
    """Tests for TranscendentTreatyOrchestration Pydantic model."""

    def test_default_construction(self):
        model = TranscendentTreatyOrchestration()
        assert model.orchestration_id.startswith("MCG-TRCTRY-")
        assert model.participating_civilizations == []
        assert model.transcendent_clauses == []
        assert model.orchestration_depth == 0
        assert model.treaty_transcendence_score == 0.0


class TestSovereignCivilizationHarmonizationSchema:
    """Tests for SovereignCivilizationHarmonization Pydantic model."""

    def test_id_prefix(self):
        model = SovereignCivilizationHarmonization()
        assert model.harmonization_id.startswith("MCG-CIVHAR-")

    def test_version_present(self):
        model = SovereignCivilizationHarmonization()
        assert model.__version__ == "1.0.0"


class TestContinuityPreservingGovernanceInheritanceSchema:
    """Tests for ContinuityPreservingGovernanceInheritance model."""

    def test_defaults(self):
        model = ContinuityPreservingGovernanceInheritance()
        assert model.inheritance_id.startswith("MCG-GOVINH-")
        assert model.parent_governance == ""
        assert model.inherited_rules == []
        assert model.inheritance_generation == 1
        assert model.continuity_preservation_pct == 0.0


class TestAutonomousGovernanceTranscendenceSchema:
    """Tests for AutonomousGovernanceTranscendence model."""

    def test_defaults(self):
        model = AutonomousGovernanceTranscendence()
        assert model.transcendence_id.startswith("MCG-GOVTRN-")
        assert model.transcendence_dimensions == []
        assert model.self_evolution_cycles == 0
        assert model.transcendence_progress == 0.0
        assert model.transcendence_stability == 0.0


class TestImmutableMetaGovernanceLedgerSchema:
    """Tests for ImmutableMetaGovernanceLedger model."""

    def test_defaults(self):
        model = ImmutableMetaGovernanceLedger()
        assert model.ledger_id.startswith("MCG-METALDG-")
        assert model.entry_type == ""
        assert model.meta_content_hash == ""
        assert model.previous_meta_hash == ""
        assert model.immutable_proof == ""


class TestCivilizationCoherenceScoreSchema:
    """Tests for CivilizationCoherenceScore model."""

    def test_defaults(self):
        model = CivilizationCoherenceScore()
        assert model.coherence_id.startswith("MCG-COHSCR-")
        assert model.normative_coherence == 0.0
        assert model.institutional_coherence == 0.0
        assert model.cultural_coherence == 0.0
        assert model.overall_coherence == 0.0


class TestMetaCivilizationGovernanceReportSchema:
    """Tests for MetaCivilizationGovernanceReport model."""

    def test_default_construction(self):
        report = MetaCivilizationGovernanceReport()
        assert report.report_id.startswith("MCG-")
        assert report.generated_at is not None
        assert report.overall_meta_score == 0.0
        assert report.meta_governance_lattice is None
        assert report.transcendent_treaty_orchestration is None
        assert report.sovereign_civilization_harmonization is None
        assert report.continuity_preserving_governance_inheritance is None
        assert report.autonomous_governance_transcendence is None
        assert report.immutable_meta_governance_ledger is None
        assert report.civilization_coherence_score is None

    def test_with_sub_models(self):
        now = datetime.utcnow()
        lattice = MetaGovernanceLattice(
            governance_dimensions=["ethical"],
            lattice_nodes=5,
            cross_linkage_density=0.5,
            lattice_stability=0.7,
        )
        coherence = CivilizationCoherenceScore(
            normative_coherence=0.8,
            institutional_coherence=0.7,
            cultural_coherence=0.6,
            overall_coherence=0.71,
        )
        report = MetaCivilizationGovernanceReport(
            generated_at=now,
            meta_governance_lattice=lattice,
            civilization_coherence_score=coherence,
            overall_meta_score=0.75,
            summary="Test summary",
        )
        assert report.meta_governance_lattice is not None
        assert report.meta_governance_lattice.lattice_nodes == 5
        assert report.civilization_coherence_score is not None
        assert report.civilization_coherence_score.normative_coherence == 0.8
        assert report.overall_meta_score == 0.75
        assert report.summary == "Test summary"


# ============================================================
# Component Tests (7 components)
# ============================================================


class TestMetaGovernanceLatticeBuilder:
    """Tests for MetaGovernanceLatticeBuilder component."""

    def test_build_empty_data(self):
        builder = MetaGovernanceLatticeBuilder()
        result = builder.build()
        assert result["governance_dimensions"] == []
        assert result["lattice_nodes"] == 0
        assert result["cross_linkage_density"] == 0.0
        assert result["lattice_stability"] == 0.0

    def test_build_with_dimensions(self):
        data = {"governance_dimensions": ["ethical", "structural", "cultural"], "lattice_nodes": 10}
        builder = MetaGovernanceLatticeBuilder(data)
        result = builder.build()
        assert len(result["governance_dimensions"]) == 3
        assert result["lattice_nodes"] == 10
        assert result["cross_linkage_density"] > 0.0
        assert result["lattice_stability"] > 0.0

    def test_to_schema(self):
        builder = MetaGovernanceLatticeBuilder(
            {"governance_dimensions": ["X"], "lattice_nodes": 3, "cross_linkage_density": 0.5, "lattice_stability": 0.9}
        )
        result = builder.build()
        schema = builder.to_schema(result)
        assert isinstance(schema, MetaGovernanceLattice)
        assert schema.lattice_nodes == 3
        assert schema.lattice_stability == 0.9


class TestTranscendentTreatyOrchestrationEngine:
    """Tests for TranscendentTreatyOrchestrationEngine component."""

    def test_orchestrate_empty(self):
        engine = TranscendentTreatyOrchestrationEngine()
        result = engine.orchestrate()
        assert result["participating_civilizations"] == []
        assert result["transcendent_clauses"] == []
        assert result["orchestration_depth"] == 0
        assert "treaty_hash" in result

    def test_orchestrate_with_data(self):
        data = {
            "participating_civilizations": ["CivA", "CivB"],
            "transcendent_clauses": ["peace", "trade"],
            "orchestration_depth": 5,
        }
        engine = TranscendentTreatyOrchestrationEngine(data)
        result = engine.orchestrate()
        assert len(result["participating_civilizations"]) == 2
        assert result["orchestration_depth"] == 5
        assert result["treaty_transcendence_score"] > 0.0
        assert len(result["treaty_hash"]) == 64

    def test_hash_deterministic(self):
        data = {
            "participating_civilizations": ["CivA", "CivB"],
            "transcendent_clauses": ["peace"],
        }
        e1 = TranscendentTreatyOrchestrationEngine(data)
        e2 = TranscendentTreatyOrchestrationEngine(data)
        assert e1.orchestrate()["treaty_hash"] == e2.orchestrate()["treaty_hash"]

    def test_hash_is_sha256(self):
        import hashlib
        data = {
            "participating_civilizations": ["Test"],
            "transcendent_clauses": ["clause1"],
        }
        engine = TranscendentTreatyOrchestrationEngine(data)
        result = engine.orchestrate()
        expected = hashlib.sha256("Test||clause1".encode("utf-8")).hexdigest()
        assert result["treaty_hash"] == expected


class TestSovereignCivilizationHarmonizationEngine:
    """Tests for SovereignCivilizationHarmonizationEngine component."""

    def test_harmonize_empty(self):
        engine = SovereignCivilizationHarmonizationEngine()
        result = engine.harmonize()
        assert result["source_civilizations"] == []
        assert result["harmonized_policies"] == 0
        assert result["conflict_resolution_count"] == 0
        assert result["harmonization_coherence"] == 0.0

    def test_harmonize_with_sources(self):
        data = {"source_civilizations": ["CivX", "CivY", "CivZ"], "harmonized_policies": 15}
        engine = SovereignCivilizationHarmonizationEngine(data)
        result = engine.harmonize()
        assert result["harmonized_policies"] == 15
        assert len(result["source_civilizations"]) == 3
        assert result["harmonization_coherence"] > 0.0

    def test_to_schema(self):
        engine = SovereignCivilizationHarmonizationEngine(
            {"source_civilizations": ["CivA"], "harmonized_policies": 5, "conflict_resolution_count": 2}
        )
        result = engine.harmonize()
        schema = engine.to_schema(result)
        assert isinstance(schema, SovereignCivilizationHarmonization)
        assert schema.harmonized_policies == 5


class TestContinuityPreservingGovernanceInheritanceEngine:
    """Tests for ContinuityPreservingGovernanceInheritanceEngine component."""

    def test_inherit_empty(self):
        engine = ContinuityPreservingGovernanceInheritanceEngine()
        result = engine.inherit()
        assert result["parent_governance"] == ""
        assert result["inherited_rules"] == []
        assert result["inheritance_generation"] == 1
        assert result["continuity_preservation_pct"] == 0.0

    def test_inherit_with_data(self):
        data = {
            "parent_governance": "RomanLaw",
            "inherited_rules": ["rule1", "rule2", "rule3"],
            "inheritance_generation": 3,
        }
        engine = ContinuityPreservingGovernanceInheritanceEngine(data)
        result = engine.inherit()
        assert result["parent_governance"] == "RomanLaw"
        assert len(result["inherited_rules"]) == 3
        assert result["inheritance_generation"] == 3
        assert result["continuity_preservation_pct"] > 0.0
        assert "lineage_hash" in result

    def test_lineage_hash_is_sha256(self):
        import hashlib
        data = {
            "parent_governance": "Parent",
            "inherited_rules": ["ruleA"],
            "inheritance_generation": 2,
        }
        engine = ContinuityPreservingGovernanceInheritanceEngine(data)
        result = engine.inherit()
        expected_content = "Parent||2||ruleA"
        expected = hashlib.sha256(expected_content.encode("utf-8")).hexdigest()
        assert result["lineage_hash"] == expected


class TestAutonomousGovernanceTranscendenceEngine:
    """Tests for AutonomousGovernanceTranscendenceEngine component."""

    def test_transcend_empty(self):
        engine = AutonomousGovernanceTranscendenceEngine()
        result = engine.transcend()
        assert result["transcendence_dimensions"] == []
        assert result["self_evolution_cycles"] == 0
        assert result["transcendence_progress"] == 0.0
        assert result["transcendence_stability"] == 0.0

    def test_transcend_with_data(self):
        data = {
            "transcendence_dimensions": ["ethical", "structural", "cultural"],
            "self_evolution_cycles": 50,
        }
        engine = AutonomousGovernanceTranscendenceEngine(data)
        result = engine.transcend()
        assert len(result["transcendence_dimensions"]) == 3
        assert result["self_evolution_cycles"] == 50
        assert result["transcendence_progress"] > 0.0
        assert result["transcendence_stability"] > 0.0

    def test_to_schema(self):
        engine = AutonomousGovernanceTranscendenceEngine(
            {"transcendence_dimensions": ["ethical"], "self_evolution_cycles": 10}
        )
        result = engine.transcend()
        schema = engine.to_schema(result)
        assert isinstance(schema, AutonomousGovernanceTranscendence)
        assert schema.self_evolution_cycles == 10


class TestImmutableMetaGovernanceLedgerEngine:
    """Tests for ImmutableMetaGovernanceLedgerEngine component."""

    def test_record_empty(self):
        engine = ImmutableMetaGovernanceLedgerEngine()
        result = engine.record()
        assert result["entry_type"] == "governance_event"
        assert len(result["meta_content_hash"]) == 64
        assert result["previous_meta_hash"] == ""
        assert len(result["immutable_proof"]) == 64

    def test_record_with_content(self):
        data = {"entry_type": "policy_change", "meta_content": "new_policy_v1"}
        engine = ImmutableMetaGovernanceLedgerEngine(data)
        result = engine.record()
        assert result["entry_type"] == "policy_change"
        assert len(result["meta_content_hash"]) == 64

    def test_hash_chain_links(self):
        engine = ImmutableMetaGovernanceLedgerEngine(
            {"entry_type": "genesis", "meta_content": "block1"}
        )
        r1 = engine.record()
        engine = ImmutableMetaGovernanceLedgerEngine(
            {"entry_type": "next", "meta_content": "block2"}
        )
        r2 = engine.record()
        assert r2["previous_meta_hash"] == ""
        # Create a chained ledger by sharing the same instance
        engine2 = ImmutableMetaGovernanceLedgerEngine(
            {"entry_type": "chained", "meta_content": "chained_content", "previous_meta_hash": r1["meta_content_hash"]}
        )
        r3 = engine2.record()
        assert r3["previous_meta_hash"] == r1["meta_content_hash"]
        assert r3["immutable_proof"] != r1["immutable_proof"]


class TestCivilizationCoherenceScorer:
    """Tests for CivilizationCoherenceScorer component."""

    def test_score_empty(self):
        scorer = CivilizationCoherenceScorer()
        result = scorer.score()
        assert result["normative_coherence"] == 0.5
        assert result["institutional_coherence"] == 0.5
        assert result["cultural_coherence"] == 0.5
        assert result["overall_coherence"] == 0.5

    def test_score_custom(self):
        data = {
            "normative_coherence": 0.9,
            "institutional_coherence": 0.8,
            "cultural_coherence": 0.7,
        }
        scorer = CivilizationCoherenceScorer(data)
        result = scorer.score()
        assert result["normative_coherence"] == 0.9
        assert result["institutional_coherence"] == 0.8
        assert result["cultural_coherence"] == 0.7
        assert result["overall_coherence"] > 0.0
        # 0.9*0.4 + 0.8*0.35 + 0.7*0.25 = 0.36 + 0.28 + 0.175 = 0.815
        assert abs(result["overall_coherence"] - 0.815) < 0.001

    def test_to_schema(self):
        scorer = CivilizationCoherenceScorer(
            {"normative_coherence": 0.8, "institutional_coherence": 0.7, "cultural_coherence": 0.6}
        )
        result = scorer.score()
        schema = scorer.to_schema(result)
        assert isinstance(schema, CivilizationCoherenceScore)
        assert schema.normative_coherence == 0.8


# ============================================================
# Engine Tests
# ============================================================


class TestMetaCivilizationGovernanceEngine:
    """Tests for MetaCivilizationGovernanceEngine singleton."""

    def test_singleton_same_instance(self):
        MetaCivilizationGovernanceEngine.reset_instance()
        e1 = MetaCivilizationGovernanceEngine()
        e2 = MetaCivilizationGovernanceEngine()
        assert e1 is e2

    def test_thread_safety(self):
        MetaCivilizationGovernanceEngine.reset_instance()
        instances: list[MetaCivilizationGovernanceEngine] = []

        def get_instance():
            instances.append(MetaCivilizationGovernanceEngine())

        threads = [threading.Thread(target=get_instance) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        assert all(inst is instances[0] for inst in instances)

    def test_assess_empty_data(self):
        MetaCivilizationGovernanceEngine.reset_instance()
        engine = MetaCivilizationGovernanceEngine()
        report = engine.assess()
        assert isinstance(report, MetaCivilizationGovernanceReport)
        assert report.overall_meta_score > 0.0
        assert report.meta_governance_lattice is not None
        assert report.transcendent_treaty_orchestration is not None
        assert report.sovereign_civilization_harmonization is not None
        assert report.continuity_preserving_governance_inheritance is not None
        assert report.autonomous_governance_transcendence is not None
        assert report.immutable_meta_governance_ledger is not None
        assert report.civilization_coherence_score is not None

    def test_assess_full_data(self):
        MetaCivilizationGovernanceEngine.reset_instance()
        engine = MetaCivilizationGovernanceEngine()
        data = {
            "lattice": {
                "governance_dimensions": ["ethical", "structural", "economic", "cultural", "digital"],
                "lattice_nodes": 20,
                "cross_linkage_density": 0.65,
                "lattice_stability": 0.82,
            },
            "treaty": {
                "participating_civilizations": ["CivAlpha", "CivBeta", "CivGamma"],
                "transcendent_clauses": ["non_aggression", "resource_sharing", "knowledge_exchange", "cultural_preservation"],
                "orchestration_depth": 4,
            },
            "harmonization": {
                "source_civilizations": ["CivAlpha", "CivBeta", "CivGamma"],
                "harmonized_policies": 30,
                "conflict_resolution_count": 15,
            },
            "inheritance": {
                "parent_governance": "AncientAthens",
                "inherited_rules": ["democratic_participation", "rule_of_law", "jury_system"],
                "inheritance_generation": 4,
            },
            "transcendence": {
                "transcendence_dimensions": ["ethical", "structural", "cultural", "technological"],
                "self_evolution_cycles": 200,
            },
            "ledger": {
                "entry_type": "governance_assessment",
                "meta_content": "Full meta-civilization governance assessment v1",
            },
            "coherence": {
                "normative_coherence": 0.88,
                "institutional_coherence": 0.76,
                "cultural_coherence": 0.82,
            },
        }
        report = engine.assess(data)
        assert report.overall_meta_score > 0.0
        assert report.meta_governance_lattice is not None
        assert report.meta_governance_lattice.lattice_nodes == 20
        assert report.transcendent_treaty_orchestration is not None
        assert len(report.transcendent_treaty_orchestration.participating_civilizations) == 3
        assert report.sovereign_civilization_harmonization is not None
        assert report.sovereign_civilization_harmonization.harmonized_policies == 30
        assert report.continuity_preserving_governance_inheritance is not None
        assert report.continuity_preserving_governance_inheritance.parent_governance == "AncientAthens"
        assert report.autonomous_governance_transcendence is not None
        assert report.autonomous_governance_transcendence.self_evolution_cycles == 200
        assert report.immutable_meta_governance_ledger is not None
        assert report.immutable_meta_governance_ledger.entry_type == "governance_assessment"
        assert report.civilization_coherence_score is not None
        assert abs(report.civilization_coherence_score.normative_coherence - 0.88) < 0.001
        assert report.summary != ""

    def test_reset_instance(self):
        MetaCivilizationGovernanceEngine.reset_instance()
        e1 = MetaCivilizationGovernanceEngine()
        MetaCivilizationGovernanceEngine.reset_instance()
        e2 = MetaCivilizationGovernanceEngine()
        assert e1 is not e2


# ============================================================
# Reporter Tests
# ============================================================


class TestMetaCivilizationGovernanceReporter:
    """Tests for MetaCivilizationGovernanceReporter."""

    @staticmethod
    def _make_report() -> MetaCivilizationGovernanceReport:
        MetaCivilizationGovernanceEngine.reset_instance()
        engine = MetaCivilizationGovernanceEngine()
        return engine.assess()

    def test_export_json(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = MetaCivilizationGovernanceReporter(output_dir=tmpdir)
            report = self._make_report()
            path = reporter.export_json(report)
            assert os.path.exists(path)
            assert path.endswith(".json")
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"].startswith("MCG-")
            assert "overall_meta_score" in data

    def test_export_markdown(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = MetaCivilizationGovernanceReporter(output_dir=tmpdir)
            report = self._make_report()
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            assert path.endswith(".md")
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            assert "# Meta-Civilization Governance Report" in content
            assert "Overall Meta-Score" in content

    def test_export_html(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = MetaCivilizationGovernanceReporter(output_dir=tmpdir)
            report = self._make_report()
            path = reporter.export_html(report)
            assert os.path.exists(path)
            assert path.endswith(".html")
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            assert "<!DOCTYPE html>" in content
            assert "Overall Meta-Score" in content

    def test_creates_output_dir(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = os.path.join(tmpdir, "nested", "reports")
            reporter = MetaCivilizationGovernanceReporter(output_dir=out_dir)
            report = self._make_report()
            path = reporter.export_json(report)
            assert os.path.exists(path)
            assert os.path.isdir(out_dir)

    def test_custom_filenames(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = MetaCivilizationGovernanceReporter(output_dir=tmpdir)
            report = self._make_report()
            json_path = reporter.export_json(report, "custom.json")
            md_path = reporter.export_markdown(report, "custom.md")
            html_path = reporter.export_html(report, "custom.html")
            assert os.path.basename(json_path) == "custom.json"
            assert os.path.basename(md_path) == "custom.md"
            assert os.path.basename(html_path) == "custom.html"
