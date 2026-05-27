"""Unit tests for civilization.governance package."""
from __future__ import annotations

import json
import os
import tempfile

import pytest

from civilization.governance.autonomous_law import AutonomousLawPropagator
from civilization.governance.civilization_ledger import CivilizationLedgerEngine
from civilization.governance.constitution_engine import CivilizationConstitutionEngine
from civilization.governance.engine import CivilizationGovernanceEngine
from civilization.governance.ethics_lattice import SovereignEthicsLatticeBuilder
from civilization.governance.inter_region_negotiator import InterRegionNegotiationEngine
from civilization.governance.policy_harmonizer import PolicyHarmonizationEngine
from civilization.governance.reporter import CivilizationGovernanceReporter
from civilization.governance.schemas import (
    PREFIX,
    AutonomousLaw,
    CivilizationConstitution,
    CivilizationGovernanceReport,
    CivilizationLedgerRecord,
    InterRegionNegotiation,
    PolicyHarmonization,
    SovereignEthicsLattice,
    TreatyReasoning,
)
from civilization.governance.treaty_reasoner import TreatyReasoningEngine


# ---------------------------------------------------------------------------
# Schema default tests
# ---------------------------------------------------------------------------

class TestCivilizationConstitutionDefaults:
    def test_default_values(self):
        obj = CivilizationConstitution()
        assert obj.constitution_id.startswith(f"{PREFIX}-CONST-")
        assert obj.articles == []
        assert obj.ratified_regions == 0
        assert obj.amendment_count == 0
        assert obj.stability_score == 0.0
        assert obj.is_active is True
        assert obj.lineage_hash == ""

    def test_custom_articles(self):
        obj = CivilizationConstitution(articles=["Art I"], ratified_regions=3, stability_score=85.5)
        assert obj.articles == ["Art I"]
        assert obj.ratified_regions == 3
        assert obj.stability_score == 85.5

    def test_version_field(self):
        obj = CivilizationConstitution()
        assert obj.__version__ == "1.0.0"


class TestSovereignEthicsLatticeDefaults:
    def test_default_values(self):
        obj = SovereignEthicsLattice()
        assert obj.ethics_id.startswith(f"{PREFIX}-ETHICS-")
        assert obj.ethical_principles == []
        assert obj.conflict_resolution_rules == []
        assert obj.ethical_coverage_pct == 0.0
        assert obj.lattice_stability == 0.0


class TestAutonomousLawDefaults:
    def test_default_values(self):
        obj = AutonomousLaw()
        assert obj.law_id.startswith(f"{PREFIX}-LAW-")
        assert obj.law_name == ""
        assert obj.jurisdiction == ""
        assert obj.auto_propagated is False
        assert obj.propagation_signature == ""
        assert obj.enforcement_status == "pending"


class TestTreatyReasoningDefaults:
    def test_default_values(self):
        obj = TreatyReasoning()
        assert obj.treaty_id.startswith(f"{PREFIX}-TREATY-")
        assert obj.participating_regions == []
        assert obj.treaty_terms == []
        assert obj.reasoning_chain == []
        assert obj.agreement_probability == 0.0


class TestPolicyHarmonizationDefaults:
    def test_default_values(self):
        obj = PolicyHarmonization()
        assert obj.harmonization_id.startswith(f"{PREFIX}-HARMON-")
        assert obj.source_policies == []
        assert obj.harmonized_policy == ""
        assert obj.conflict_resolved is False
        assert obj.harmonization_score == 0.0


class TestInterRegionNegotiationDefaults:
    def test_default_values(self):
        obj = InterRegionNegotiation()
        assert obj.negotiation_id.startswith(f"{PREFIX}-NEG-")
        assert obj.region_a == ""
        assert obj.region_b == ""
        assert obj.negotiation_topic == ""
        assert obj.resolution_status == "pending"
        assert obj.signed_agreement_hash == ""


class TestCivilizationLedgerRecordDefaults:
    def test_default_values(self):
        obj = CivilizationLedgerRecord()
        assert obj.ledger_id.startswith(f"{PREFIX}-LEDGER-")
        assert obj.entry_type == ""
        assert obj.content_hash == ""
        assert obj.previous_hash == ""
        assert obj.signature == ""
        assert obj.immutable_proof == ""


class TestCivilizationGovernanceReportDefaults:
    def test_default_values(self):
        obj = CivilizationGovernanceReport()
        assert obj.report_id.startswith(f"{PREFIX}-")
        assert obj.constitution is None
        assert obj.ethics_lattice is None
        assert obj.autonomous_laws == []
        assert obj.treaties == []
        assert obj.harmonizations == []
        assert obj.negotiations == []
        assert obj.ledger_records == []
        assert obj.overall_civilization_score == 0.0
        assert obj.summary == ""


# ---------------------------------------------------------------------------
# Component tests
# ---------------------------------------------------------------------------

class TestConstitutionEngine:
    def test_govern_default(self):
        engine = CivilizationConstitutionEngine()
        result = engine.govern({})
        assert "constitution_id" in result
        assert len(result["articles"]) == 1
        assert result["stability_score"] > 0
        assert result["is_active"] is True
        assert len(result["lineage_hash"]) == 64

    def test_govern_with_data(self):
        engine = CivilizationConstitutionEngine()
        result = engine.govern({
            "articles": ["Art I", "Art II"],
            "amendments": ["Amd I"],
            "ratified_regions": 5,
            "is_active": True,
        })
        assert result["articles"] == ["Art I", "Art II", "Amd I"]
        assert result["amendment_count"] == 1
        assert result["ratified_regions"] == 5

    def test_to_schema(self):
        engine = CivilizationConstitutionEngine()
        result = engine.govern({})
        schema = engine.to_schema(result)
        assert isinstance(schema, CivilizationConstitution)
        assert schema.constitution_id == result["constitution_id"]
        assert schema.stability_score == result["stability_score"]


class TestEthicsLatticeBuilder:
    def test_build_default(self):
        builder = SovereignEthicsLatticeBuilder()
        result = builder.build({})
        assert len(result["ethical_principles"]) == 4
        assert result["ethical_coverage_pct"] == 100.0
        assert result["lattice_stability"] >= 0

    def test_build_custom(self):
        builder = SovereignEthicsLatticeBuilder()
        result = builder.build({
            "principles": ["A", "B"],
            "resolution_rules": ["Rule 1"],
        })
        assert len(result["ethical_principles"]) == 2
        assert result["ethical_coverage_pct"] == 50.0

    def test_to_schema(self):
        builder = SovereignEthicsLatticeBuilder()
        result = builder.build({})
        schema = builder.to_schema(result)
        assert isinstance(schema, SovereignEthicsLattice)
        assert schema.ethics_id == result["ethics_id"]


class TestAutonomousLawPropagator:
    def test_propagate_default(self):
        propagator = AutonomousLawPropagator()
        result = propagator.propagate({})
        assert result["law_name"] == "Autonomous Governance Act"
        assert result["jurisdiction"] == "All Regions"
        assert result["auto_propagated"] is True
        assert len(result["propagation_signature"]) == 64

    def test_propagate_custom(self):
        propagator = AutonomousLawPropagator()
        result = propagator.propagate({
            "law_name": "Data Privacy Act",
            "jurisdiction": "Region-East",
            "enforcement_status": "enforced",
        })
        assert result["law_name"] == "Data Privacy Act"
        assert result["enforcement_status"] == "enforced"

    def test_to_schema(self):
        propagator = AutonomousLawPropagator()
        result = propagator.propagate({})
        schema = propagator.to_schema(result)
        assert isinstance(schema, AutonomousLaw)
        assert schema.propagation_signature == result["propagation_signature"]


class TestTreatyReasoningEngine:
    def test_reason_default(self):
        engine = TreatyReasoningEngine()
        result = engine.reason({})
        assert len(result["participating_regions"]) == 2
        assert len(result["treaty_terms"]) == 3
        assert result["agreement_probability"] > 0

    def test_to_schema(self):
        engine = TreatyReasoningEngine()
        result = engine.reason({})
        schema = engine.to_schema(result)
        assert isinstance(schema, TreatyReasoning)
        assert schema.agreement_probability == result["agreement_probability"]


class TestPolicyHarmonizationEngine:
    def test_harmonize_default(self):
        engine = PolicyHarmonizationEngine()
        result = engine.harmonize({})
        assert len(result["source_policies"]) == 2
        assert result["conflict_resolved"] is True
        assert "HARMONIZED" in result["harmonized_policy"]

    def test_harmonize_single_policy(self):
        engine = PolicyHarmonizationEngine()
        result = engine.harmonize({"policies": ["Only One"]})
        assert result["conflict_resolved"] is False
        assert result["harmonization_score"] == 40.0

    def test_to_schema(self):
        engine = PolicyHarmonizationEngine()
        result = engine.harmonize({})
        schema = engine.to_schema(result)
        assert isinstance(schema, PolicyHarmonization)


class TestInterRegionNegotiationEngine:
    def test_negotiate_default(self):
        engine = InterRegionNegotiationEngine()
        result = engine.negotiate({})
        assert result["region_a"] == "Region-North"
        assert result["region_b"] == "Region-South"
        assert result["resolution_status"] == "resolved"
        assert len(result["signed_agreement_hash"]) == 64

    def test_to_schema(self):
        engine = InterRegionNegotiationEngine()
        result = engine.negotiate({})
        schema = engine.to_schema(result)
        assert isinstance(schema, InterRegionNegotiation)
        assert schema.signed_agreement_hash == result["signed_agreement_hash"]


class TestCivilizationLedgerEngine:
    def test_record_default(self):
        engine = CivilizationLedgerEngine()
        result = engine.record({})
        assert len(result["content_hash"]) == 64
        assert len(result["signature"]) == 64
        assert len(result["immutable_proof"]) == 64
        assert result["previous_hash"] == "0" * 64

    def test_record_chain(self):
        engine = CivilizationLedgerEngine()
        r1 = engine.record({"entry_type": "event", "content": "First"})
        r2 = engine.record({"entry_type": "event", "content": "Second"})
        assert r2["previous_hash"] == r1["signature"]
        assert r1["previous_hash"] == "0" * 64

    def test_to_schema(self):
        engine = CivilizationLedgerEngine()
        result = engine.record({})
        schema = engine.to_schema(result)
        assert isinstance(schema, CivilizationLedgerRecord)
        assert schema.immutable_proof == result["immutable_proof"]


# ---------------------------------------------------------------------------
# Engine integration tests
# ---------------------------------------------------------------------------

class TestCivilizationGovernanceEngine:
    def setup_method(self):
        CivilizationGovernanceEngine.reset_instance()

    def teardown_method(self):
        CivilizationGovernanceEngine.reset_instance()

    def test_singleton(self):
        e1 = CivilizationGovernanceEngine.get_instance()
        e2 = CivilizationGovernanceEngine.get_instance()
        assert e1 is e2

    def test_singleton_reset(self):
        e1 = CivilizationGovernanceEngine.get_instance()
        CivilizationGovernanceEngine.reset_instance()
        e2 = CivilizationGovernanceEngine.get_instance()
        assert e1 is not e2

    def test_assess_empty_data(self):
        engine = CivilizationGovernanceEngine.get_instance()
        report = engine.assess({})
        assert isinstance(report, CivilizationGovernanceReport)
        assert report.constitution is not None
        assert report.ethics_lattice is not None
        assert len(report.autonomous_laws) == 1
        assert len(report.treaties) == 1
        assert len(report.harmonizations) == 1
        assert len(report.negotiations) == 1
        assert len(report.ledger_records) == 1
        assert report.overall_civilization_score > 0

    def test_assess_full_data(self):
        engine = CivilizationGovernanceEngine.get_instance()
        data = {
            "constitution_data": {
                "articles": ["Art I", "Art II", "Art III"],
                "amendments": ["Amd I"],
                "ratified_regions": 7,
            },
            "ethics_data": {
                "principles": ["Autonomy", "Justice"],
                "resolution_rules": ["Priority: Autonomy"],
            },
            "law_data": [
                {"law_name": "Law A", "enforcement_status": "active"},
                {"law_name": "Law B", "enforcement_status": "pending"},
            ],
            "treaty_data": [
                {"regions": ["R1", "R2"], "terms": ["Trade"]},
            ],
            "harmonization_data": [
                {"policies": ["P1", "P2"]},
            ],
            "negotiation_data": [
                {"region_a": "North", "region_b": "South", "topic": "Resources"},
            ],
            "ledger_data": [
                {"entry_type": "audit", "content": "Record 1"},
                {"entry_type": "audit", "content": "Record 2"},
            ],
        }
        report = engine.assess(data)
        assert report.constitution is not None
        assert len(report.constitution.articles) == 4  # 3 + 1 amendment
        assert report.constitution.stability_score > 0
        assert len(report.autonomous_laws) == 2
        assert len(report.treaties) == 1
        assert len(report.ledger_records) == 2
        assert report.overall_civilization_score > 0
        assert len(report.summary) > 0


# ---------------------------------------------------------------------------
# Reporter tests
# ---------------------------------------------------------------------------

class TestCivilizationGovernanceReporter:
    def setup_method(self):
        CivilizationGovernanceEngine.reset_instance()
        self.engine = CivilizationGovernanceEngine.get_instance()
        self.report = self.engine.assess({
            "constitution_data": {"articles": ["Art I"], "ratified_regions": 3},
        })

    def teardown_method(self):
        CivilizationGovernanceEngine.reset_instance()

    def test_export_json(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CivilizationGovernanceReporter(output_dir=tmpdir)
            path = reporter.export_json(self.report, "test_report.json")
            assert os.path.isfile(path)
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            assert data["overall_civilization_score"] == self.report.overall_civilization_score
            assert data["report_id"] == self.report.report_id

    def test_export_markdown(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CivilizationGovernanceReporter(output_dir=tmpdir)
            path = reporter.export_markdown(self.report, "test_report.md")
            assert os.path.isfile(path)
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            assert "# Civilization Governance Report" in content
            assert self.report.report_id in content

    def test_export_html(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CivilizationGovernanceReporter(output_dir=tmpdir)
            path = reporter.export_html(self.report, "test_report.html")
            assert os.path.isfile(path)
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            assert "<!DOCTYPE html>" in content
            assert str(self.report.overall_civilization_score) in content

    def test_export_grafana_json(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CivilizationGovernanceReporter(output_dir=tmpdir)
            path = reporter.export_grafana_json(self.report, "test_grafana.json")
            assert os.path.isfile(path)
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            assert "dashboard" in data
            assert "title" in data["dashboard"]
            assert len(data["dashboard"]["panels"]) >= 1
            panel = data["dashboard"]["panels"][0]
            assert panel["type"] == "gauge"
            assert panel["max"] == 100

    def test_reporter_custom_filename(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CivilizationGovernanceReporter(output_dir=tmpdir)
            path = reporter.export_json(self.report, "custom_name.json")
            assert os.path.basename(path) == "custom_name.json"
