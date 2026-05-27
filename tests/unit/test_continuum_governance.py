"""tests/unit/test_continuum_governance.py — comprehensive tests for continuum governance package."""

from __future__ import annotations

import json
import os
import tempfile
import threading

import pytest

from continuum.governance.schemas import (
    PREFIX,
    ConstitutionalContinuity,
    ContinuumGovernanceReport,
    AutonomousTreatyFederation,
    CivilizationContinuityScore,
    GovernanceImmortalityModel,
    ImmutableContinuityLedger,
    InterCivilizationGovernance,
    SovereignContinuityEnforcement,
)
from continuum.governance.inter_civilization import InterCivilizationGovernanceEngine
from continuum.governance.treaty_federation import AutonomousTreatyFederationEngine
from continuum.governance.continuity_enforcement import (
    SovereignContinuityEnforcementEngine,
)
from continuum.governance.governance_immortality import GovernanceImmortalityModelEngine
from continuum.governance.constitutional_continuity import ConstitutionalContinuityEngine
from continuum.governance.continuity_scorer import CivilizationContinuityScorer
from continuum.governance.continuity_ledger import ImmutableContinuityLedgerEngine
from continuum.governance.engine import ContinuumGovernanceEngine
from continuum.governance.reporter import ContinuumGovernanceReporter


# ---------------------------------------------------------------------------
# Schema tests
# ---------------------------------------------------------------------------

class TestInterCivilizationGovernance:
    """Tests for the InterCivilizationGovernance schema."""

    def test_defaults(self):
        schema = InterCivilizationGovernance()
        assert schema.governance_id.startswith(f"{PREFIX}-ICG-")
        assert schema.connected_civilizations == []
        assert schema.governance_protocols == []
        assert schema.cross_civilization_policies == 0
        assert schema.federation_strength == 0.0
        assert schema.__version__ == "1.0.0"

    def test_id_is_unique(self):
        s1 = InterCivilizationGovernance()
        s2 = InterCivilizationGovernance()
        assert s1.governance_id != s2.governance_id


class TestAutonomousTreatyFederation:
    """Tests for the AutonomousTreatyFederation schema."""

    def test_defaults(self):
        schema = AutonomousTreatyFederation()
        assert schema.federation_id.startswith(f"{PREFIX}-ATF-")
        assert schema.member_civilizations == []
        assert schema.active_treaties == 0
        assert schema.federation_cohesion == 0.0
        assert schema.treaty_compliance_pct == 0.0

    def test_with_member_data(self):
        schema = AutonomousTreatyFederation(
            member_civilizations=["Andromeda", "Sirius"],
            active_treaties=4,
            federation_cohesion=0.85,
            treaty_compliance_pct=92.5,
        )
        assert len(schema.member_civilizations) == 2
        assert schema.active_treaties == 4
        assert schema.federation_cohesion == 0.85
        assert schema.treaty_compliance_pct == 92.5


class TestSovereignContinuityEnforcement:
    """Tests for the SovereignContinuityEnforcement schema."""

    def test_defaults(self):
        schema = SovereignContinuityEnforcement()
        assert schema.enforcement_id.startswith(f"{PREFIX}-SCE-")
        assert schema.continuity_rules == []
        assert schema.enforcement_actions == 0
        assert schema.continuity_integrity == 0.0
        assert schema.violation_count == 0

    def test_with_violations(self):
        schema = SovereignContinuityEnforcement(
            continuity_rules=["Rule Alpha", "Rule Omega"],
            violation_count=5,
        )
        assert len(schema.continuity_rules) == 2
        assert schema.violation_count == 5


class TestGovernanceImmortalityModel:
    """Tests for the GovernanceImmortalityModel schema."""

    def test_defaults(self):
        schema = GovernanceImmortalityModel()
        assert schema.immortality_id.startswith(f"{PREFIX}-GIM-")
        assert schema.immortality_strategies == []
        assert schema.projected_survival_years == 0.0
        assert schema.institutional_memory_depth == 0
        assert schema.succession_readiness == 0.0


class TestConstitutionalContinuity:
    """Tests for the ConstitutionalContinuity schema."""

    def test_defaults(self):
        schema = ConstitutionalContinuity()
        assert schema.continuity_id.startswith(f"{PREFIX}-CC-")
        assert schema.amendment_chain == []
        assert schema.constitutional_lineage_hash == ""
        assert schema.continuity_generation == 0
        assert schema.constitutional_stability == 0.0


class TestCivilizationContinuityScore:
    """Tests for the CivilizationContinuityScore schema."""

    def test_defaults(self):
        schema = CivilizationContinuityScore()
        assert schema.scoring_id.startswith(f"{PREFIX}-CCS-")
        assert schema.governance_continuity == 0.0
        assert schema.institutional_continuity == 0.0
        assert schema.cultural_continuity == 0.0
        assert schema.overall_continuity == 0.0


class TestImmutableContinuityLedger:
    """Tests for the ImmutableContinuityLedger schema."""

    def test_defaults(self):
        schema = ImmutableContinuityLedger()
        assert schema.ledger_id.startswith(f"{PREFIX}-ICL-")
        assert schema.entry_type == ""
        assert schema.continuity_hash == ""
        assert schema.previous_hash == ""
        assert schema.immutable_proof == ""


class TestContinuumGovernanceReport:
    """Tests for the ContinuumGovernanceReport schema."""

    def test_defaults(self):
        report = ContinuumGovernanceReport()
        assert report.report_id.startswith(PREFIX)
        assert report.report_id.count("-") >= 3
        assert report.inter_governance is None
        assert report.treaty_federation is None
        assert report.continuity_enforcement is None
        assert report.immortality_model is None
        assert report.constitutional_continuity is None
        assert report.continuity_score is None
        assert report.ledger_records == []
        assert report.overall_continuum_score == 0.0
        assert report.summary == ""


# ---------------------------------------------------------------------------
# Component tests
# ---------------------------------------------------------------------------

class TestInterCivilizationGovernanceEngine:
    """Tests for the InterCivilizationGovernanceEngine component."""

    def test_process_empty(self):
        engine = InterCivilizationGovernanceEngine()
        result = engine.process()
        assert "connected_civilizations" in result
        assert "governance_hash" in result
        assert "processed_at" in result
        assert result["cross_civilization_policies"] == 0

    def test_process_with_data(self):
        data = {
            "connected_civilizations": ["Terra", "Centauri", "Vega"],
            "governance_protocols": ["Diplomatic Protocol", "Trade Accord"],
            "cross_civilization_policies": 12,
        }
        engine = InterCivilizationGovernanceEngine(data)
        result = engine.process()
        assert len(result["connected_civilizations"]) == 3
        assert len(result["governance_protocols"]) == 2
        assert result["cross_civilization_policies"] == 12
        assert result["federation_strength"] > 0.0

    def test_to_schema(self):
        data = {
            "connected_civilizations": ["Terra", "Mars"],
            "governance_protocols": ["Unity Protocol"],
            "federation_strength": 0.75,
        }
        engine = InterCivilizationGovernanceEngine(data)
        result = engine.process()
        schema = engine.to_schema(result)
        assert isinstance(schema, InterCivilizationGovernance)
        assert schema.connected_civilizations == ["Terra", "Mars"]
        assert schema.federation_strength == 0.75


class TestAutonomousTreatyFederationEngine:
    """Tests for the AutonomousTreatyFederationEngine component."""

    def test_process_with_data(self):
        data = {
            "member_civilizations": ["Andromeda", "Lyra", "Orion"],
            "active_treaties": 6,
            "treaty_compliance_pct": 88.0,
        }
        engine = AutonomousTreatyFederationEngine(data)
        result = engine.process()
        assert len(result["member_civilizations"]) == 3
        assert result["active_treaties"] == 6
        assert result["treaty_compliance_pct"] == 88.0
        assert len(result["treaty_signature"]) == 64

    def test_to_schema(self):
        data = {
            "member_civilizations": ["Centauri"],
            "active_treaties": 2,
            "federation_cohesion": 0.65,
            "treaty_compliance_pct": 95.0,
        }
        engine = AutonomousTreatyFederationEngine(data)
        result = engine.process()
        schema = engine.to_schema(result)
        assert isinstance(schema, AutonomousTreatyFederation)
        assert schema.treaty_compliance_pct == 95.0


class TestSovereignContinuityEnforcementEngine:
    """Tests for the SovereignContinuityEnforcementEngine component."""

    def test_process_with_data(self):
        data = {
            "continuity_rules": ["Rule A", "Rule B", "Rule C"],
            "violation_count": 2,
        }
        engine = SovereignContinuityEnforcementEngine(data)
        result = engine.process()
        assert len(result["continuity_rules"]) == 3
        assert result["violation_count"] == 2
        assert result["enforcement_actions"] > 0
        assert result["continuity_integrity"] > 0.0
        assert len(result["enforcement_hash"]) == 64

    def test_to_schema(self):
        engine = SovereignContinuityEnforcementEngine(
            {"continuity_rules": ["Rule X"], "continuity_integrity": 0.95}
        )
        result = engine.process()
        schema = engine.to_schema(result)
        assert isinstance(schema, SovereignContinuityEnforcement)
        assert schema.continuity_integrity == 0.95


class TestGovernanceImmortalityModelEngine:
    """Tests for the GovernanceImmortalityModelEngine component."""

    def test_process_with_data(self):
        data = {
            "immortality_strategies": ["Adaptive Succession", "Memory Replication"],
            "institutional_memory_depth": 300,
            "succession_readiness": 0.88,
        }
        engine = GovernanceImmortalityModelEngine(data)
        result = engine.process()
        assert len(result["immortality_strategies"]) == 2
        assert result["institutional_memory_depth"] == 300
        assert result["succession_readiness"] == 0.88
        assert result["projected_survival_years"] > 0.0

    def test_to_schema(self):
        engine = GovernanceImmortalityModelEngine(
            {"immortality_strategies": ["Eternal Lineage"], "succession_readiness": 0.92}
        )
        result = engine.process()
        schema = engine.to_schema(result)
        assert isinstance(schema, GovernanceImmortalityModel)
        assert schema.succession_readiness == 0.92


class TestConstitutionalContinuityEngine:
    """Tests for the ConstitutionalContinuityEngine component."""

    def test_process_empty_produces_genesis_hash(self):
        engine = ConstitutionalContinuityEngine()
        result = engine.process()
        assert len(result["constitutional_lineage_hash"]) == 64
        assert result["continuity_generation"] == 1

    def test_process_with_amendments(self):
        data = {
            "amendment_chain": [
                "Article 1: Rights of Sentience",
                "Amendment: AI Personhood",
                "Amendment: Interstellar Jurisdiction",
            ],
            "continuity_generation": 3,
        }
        engine = ConstitutionalContinuityEngine(data)
        result = engine.process()
        assert len(result["amendment_chain"]) == 3
        assert result["continuity_generation"] == 3
        assert len(result["constitutional_lineage_hash"]) == 64
        assert result["constitutional_stability"] > 0.0

    def test_to_schema(self):
        engine = ConstitutionalContinuityEngine(
            {"amendment_chain": ["Founding Charter"], "constitutional_stability": 0.98}
        )
        result = engine.process()
        schema = engine.to_schema(result)
        assert isinstance(schema, ConstitutionalContinuity)
        assert schema.constitutional_stability == 0.98


class TestCivilizationContinuityScorer:
    """Tests for the CivilizationContinuityScorer component."""

    def test_process_with_defaults(self):
        engine = CivilizationContinuityScorer()
        result = engine.process()
        assert result["governance_continuity"] == 0.85
        assert result["institutional_continuity"] == 0.80
        assert result["cultural_continuity"] == 0.78
        assert result["overall_continuity"] > 0.0

    def test_process_with_custom_scores(self):
        data = {
            "governance_continuity": 0.92,
            "institutional_continuity": 0.88,
            "cultural_continuity": 0.85,
        }
        engine = CivilizationContinuityScorer(data)
        result = engine.process()
        expected_overall = round(0.92 * 0.4 + 0.88 * 0.35 + 0.85 * 0.25, 4)
        assert result["overall_continuity"] == expected_overall

    def test_to_schema(self):
        engine = CivilizationContinuityScorer(
            {"governance_continuity": 0.90, "overall_continuity": 0.87}
        )
        result = engine.process()
        schema = engine.to_schema(result)
        assert isinstance(schema, CivilizationContinuityScore)
        assert schema.overall_continuity == 0.87


class TestImmutableContinuityLedgerEngine:
    """Tests for the ImmutableContinuityLedgerEngine component."""

    def test_process_empty_creates_genesis_entry(self):
        engine = ImmutableContinuityLedgerEngine()
        result = engine.process()
        assert len(result["ledger_records"]) == 1
        assert result["ledger_records"][0]["entry_type"] == "genesis"
        assert len(result["ledger_records"][0]["continuity_hash"]) == 64

    def test_process_with_multiple_entries(self):
        data = {
            "ledger_entries": [
                {"entry_type": "governance", "content": "first decree"},
                {"entry_type": "treaty", "content": "peace accord"},
                {"entry_type": "amendment", "content": "constitutional update"},
            ]
        }
        engine = ImmutableContinuityLedgerEngine(data)
        result = engine.process()
        assert len(result["ledger_records"]) == 3
        assert result["entry_count"] == 3
        # Verify hash chaining
        rec0 = result["ledger_records"][0]
        rec1 = result["ledger_records"][1]
        assert rec1["previous_hash"] == rec0["continuity_hash"]
        assert len(result["chain_hash"]) == 64

    def test_to_schema(self):
        data = {
            "ledger_entries": [
                {"entry_type": "event", "content": "test event"},
            ]
        }
        engine = ImmutableContinuityLedgerEngine(data)
        result = engine.process()
        schemas = engine.to_schema(result)
        assert isinstance(schemas, list)
        assert len(schemas) == 1
        assert isinstance(schemas[0], ImmutableContinuityLedger)
        assert schemas[0].entry_type == "event"


# ---------------------------------------------------------------------------
# Engine tests
# ---------------------------------------------------------------------------

class TestContinuumGovernanceEngine:
    """Tests for the ContinuumGovernanceEngine singleton."""

    def test_singleton_returns_same_instance(self):
        ContinuumGovernanceEngine.reset_instance()
        e1 = ContinuumGovernanceEngine.get_instance()
        e2 = ContinuumGovernanceEngine.get_instance()
        assert e1 is e2

    def test_singleton_thread_safety(self):
        ContinuumGovernanceEngine.reset_instance()
        instances: list[ContinuumGovernanceEngine] = []

        def _capture() -> None:
            instances.append(ContinuumGovernanceEngine.get_instance())

        threads = [threading.Thread(target=_capture) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        first = instances[0]
        for inst in instances:
            assert inst is first

    def test_reset_instance(self):
        e1 = ContinuumGovernanceEngine.get_instance()
        ContinuumGovernanceEngine.reset_instance()
        e2 = ContinuumGovernanceEngine.get_instance()
        assert e1 is not e2

    def test_assess_empty_returns_report(self):
        ContinuumGovernanceEngine.reset_instance()
        engine = ContinuumGovernanceEngine.get_instance()
        report = engine.assess()
        assert isinstance(report, ContinuumGovernanceReport)
        assert report.report_id.startswith(PREFIX)
        assert report.inter_governance is not None
        assert report.treaty_federation is not None
        assert report.continuity_enforcement is not None
        assert report.immortality_model is not None
        assert report.constitutional_continuity is not None
        assert report.continuity_score is not None
        assert len(report.ledger_records) >= 1
        assert report.overall_continuum_score > 0.0
        assert len(report.summary) > 0

    def test_assess_with_full_data(self):
        ContinuumGovernanceEngine.reset_instance()
        engine = ContinuumGovernanceEngine.get_instance()
        data = {
            "inter_civilization": {
                "connected_civilizations": ["Terra", "Mars", "Venus"],
                "governance_protocols": ["Diplomacy", "Trade"],
                "cross_civilization_policies": 9,
            },
            "treaty_federation": {
                "member_civilizations": ["Terra", "Mars"],
                "active_treaties": 5,
                "treaty_compliance_pct": 95.0,
            },
            "continuity_enforcement": {
                "continuity_rules": ["Rule 1", "Rule 2"],
                "violation_count": 1,
            },
            "governance_immortality": {
                "immortality_strategies": ["Adaptive Governance"],
                "institutional_memory_depth": 250,
                "succession_readiness": 0.85,
            },
            "constitutional_continuity": {
                "amendment_chain": ["Charter", "Bill of Rights"],
                "continuity_generation": 3,
            },
            "continuity_scorer": {
                "governance_continuity": 0.90,
                "institutional_continuity": 0.85,
                "cultural_continuity": 0.80,
            },
            "continuity_ledger": {
                "ledger_entries": [
                    {"entry_type": "founding", "content": "continuum established"},
                ]
            },
        }
        report = engine.assess(data)
        assert report.inter_governance is not None
        assert len(report.inter_governance.connected_civilizations) == 3
        assert report.treaty_federation is not None
        assert report.treaty_federation.treaty_compliance_pct == 95.0
        assert report.continuity_enforcement is not None
        assert report.continuity_enforcement.violation_count == 1
        assert report.immortality_model is not None
        assert report.immortality_model.succession_readiness == 0.85
        assert report.constitutional_continuity is not None
        assert report.constitutional_continuity.continuity_generation == 3
        assert report.continuity_score is not None
        assert report.continuity_score.governance_continuity == 0.90
        assert len(report.ledger_records) == 1
        assert report.overall_continuum_score > 0.0


# ---------------------------------------------------------------------------
# Reporter tests
# ---------------------------------------------------------------------------

class TestContinuumGovernanceReporter:
    """Tests for the ContinuumGovernanceReporter."""

    @pytest.fixture
    def sample_report(self) -> ContinuumGovernanceReport:
        ContinuumGovernanceEngine.reset_instance()
        engine = ContinuumGovernanceEngine.get_instance()
        return engine.assess()

    def test_creates_output_dir(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ContinuumGovernanceReporter(output_dir=tmpdir)
            assert os.path.isdir(reporter.output_dir)

    def test_export_json(self, sample_report):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ContinuumGovernanceReporter(output_dir=tmpdir)
            path = reporter.export_json(sample_report)
            assert os.path.isfile(path)
            assert path.endswith(".json")
            with open(path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            assert "report_id" in data
            assert "overall_continuum_score" in data
            assert "summary" in data

    def test_export_markdown(self, sample_report):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ContinuumGovernanceReporter(output_dir=tmpdir)
            path = reporter.export_markdown(sample_report)
            assert os.path.isfile(path)
            assert path.endswith(".md")
            with open(path, "r", encoding="utf-8") as fh:
                content = fh.read()
            assert "# Continuum Governance Report" in content
            assert sample_report.report_id in content
            assert "## Summary" in content

    def test_export_html(self, sample_report):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ContinuumGovernanceReporter(output_dir=tmpdir)
            path = reporter.export_html(sample_report)
            assert os.path.isfile(path)
            assert path.endswith(".html")
            with open(path, "r", encoding="utf-8") as fh:
                content = fh.read()
            assert "<!DOCTYPE html>" in content
            assert sample_report.report_id in content
            assert '<div class="summary-box">' in content
            assert "Inter-Civilization Governance" in content

    def test_all_exports_to_same_directory(self, sample_report):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ContinuumGovernanceReporter(output_dir=tmpdir)
            json_path = reporter.export_json(sample_report)
            md_path = reporter.export_markdown(sample_report)
            html_path = reporter.export_html(sample_report)
            assert os.path.dirname(json_path) == tmpdir
            assert os.path.dirname(md_path) == tmpdir
            assert os.path.dirname(html_path) == tmpdir
