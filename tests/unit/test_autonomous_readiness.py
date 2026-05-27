from __future__ import annotations

import copy
import hashlib
import json
import os
import tempfile
import threading
import uuid
from datetime import datetime

import pytest

from certification.autonomous_readiness.schemas import (
    AutonomyLevelAssessment,
    DeterministicReplayCertification,
    RollbackCertification,
    ChaosValidationCertification,
    ExplainabilityCertification,
    TenantIsolationCertification,
    GovernanceApprovalCertification,
    AutonomousReadinessReport,
    PREFIX,
)
from certification.autonomous_readiness.autonomy_assessor import AutonomyLevelAssessor
from certification.autonomous_readiness.replay_certifier import DeterministicReplayCertifier
from certification.autonomous_readiness.rollback_certifier import RollbackCertificationEngine
from certification.autonomous_readiness.chaos_certifier import ChaosValidationCertifier
from certification.autonomous_readiness.explainability_certifier import ExplainabilityCertifier
from certification.autonomous_readiness.tenant_certifier import TenantIsolationCertifier
from certification.autonomous_readiness.governance_certifier import GovernanceApprovalCertifier
from certification.autonomous_readiness.engine import AutonomousReadinessEngine
from certification.autonomous_readiness.reporter import AutonomousReadinessReporter


# ---------------------------------------------------------------------------
# Schema defaults
# ---------------------------------------------------------------------------

class TestAutonomyLevelAssessmentDefaults:
    def test_defaults(self) -> None:
        obj = AutonomyLevelAssessment()
        assert obj.assessment_id.startswith(f"{PREFIX}-AL-")
        assert obj.current_level == "LEVEL_0"
        assert obj.level_score == 0.0
        assert obj.assessment_criteria == []
        assert obj.leveled_up is False
        assert obj.assessment_hash == ""

    def test_custom_values(self) -> None:
        obj = AutonomyLevelAssessment(
            assessment_id="CAR-AL-custom",
            current_level="LEVEL_3",
            level_score=0.75,
            assessment_criteria=["criterion_a", "criterion_b"],
            leveled_up=True,
            assessment_hash="abc123",
        )
        assert obj.assessment_id == "CAR-AL-custom"
        assert obj.current_level == "LEVEL_3"
        assert obj.level_score == 0.75
        assert obj.assessment_criteria == ["criterion_a", "criterion_b"]
        assert obj.leveled_up is True
        assert obj.assessment_hash == "abc123"


class TestDeterministicReplayCertificationDefaults:
    def test_defaults(self) -> None:
        obj = DeterministicReplayCertification()
        assert obj.cert_id.startswith(f"{PREFIX}-DR-")
        assert obj.replay_tests_passed == 0
        assert obj.replay_tests_total == 0
        assert obj.replay_certification_score == 0.0
        assert obj.deterministic_verified is False
        assert obj.replay_hash_chain == ""

    def test_custom_values(self) -> None:
        obj = DeterministicReplayCertification(
            cert_id="CAR-DR-custom",
            replay_tests_passed=5,
            replay_tests_total=10,
            replay_certification_score=0.5,
            deterministic_verified=False,
            replay_hash_chain="hash123",
        )
        assert obj.cert_id == "CAR-DR-custom"
        assert obj.replay_tests_passed == 5
        assert obj.replay_tests_total == 10
        assert obj.replay_certification_score == 0.5
        assert obj.deterministic_verified is False
        assert obj.replay_hash_chain == "hash123"


class TestRollbackCertificationDefaults:
    def test_defaults(self) -> None:
        obj = RollbackCertification()
        assert obj.cert_id.startswith(f"{PREFIX}-RC-")
        assert obj.rollback_tests_passed == 0
        assert obj.rollback_tests_total == 0
        assert obj.rollback_certification_score == 0.0
        assert obj.rollback_verified is False
        assert obj.safe_rollback_hash == ""

    def test_custom_values(self) -> None:
        obj = RollbackCertification(
            cert_id="CAR-RC-custom",
            rollback_tests_passed=8,
            rollback_tests_total=10,
            rollback_certification_score=0.8,
            rollback_verified=True,
            safe_rollback_hash="hash_rb",
        )
        assert obj.cert_id == "CAR-RC-custom"
        assert obj.rollback_tests_passed == 8
        assert obj.rollback_tests_total == 10
        assert obj.rollback_certification_score == 0.8
        assert obj.rollback_verified is True
        assert obj.safe_rollback_hash == "hash_rb"


class TestChaosValidationCertificationDefaults:
    def test_defaults(self) -> None:
        obj = ChaosValidationCertification()
        assert obj.cert_id.startswith(f"{PREFIX}-CV-")
        assert obj.chaos_tests_passed == 0
        assert obj.chaos_tests_total == 0
        assert obj.chaos_resilience_score == 0.0
        assert obj.chaos_verified is False
        assert obj.chaos_hash == ""

    def test_custom_values(self) -> None:
        obj = ChaosValidationCertification(
            cert_id="CAR-CV-custom",
            chaos_tests_passed=7,
            chaos_tests_total=10,
            chaos_resilience_score=0.7,
            chaos_verified=False,
            chaos_hash="hash_ch",
        )
        assert obj.cert_id == "CAR-CV-custom"
        assert obj.chaos_tests_passed == 7
        assert obj.chaos_tests_total == 10
        assert obj.chaos_resilience_score == 0.7
        assert obj.chaos_verified is False
        assert obj.chaos_hash == "hash_ch"


class TestExplainabilityCertificationDefaults:
    def test_defaults(self) -> None:
        obj = ExplainabilityCertification()
        assert obj.cert_id.startswith(f"{PREFIX}-EC-")
        assert obj.explainability_score == 0.0
        assert obj.explanations_validated == 0
        assert obj.black_box_violations == 0
        assert obj.explainability_verified is False
        assert obj.explanation_hash == ""

    def test_custom_values(self) -> None:
        obj = ExplainabilityCertification(
            cert_id="CAR-EC-custom",
            explainability_score=0.9,
            explanations_validated=45,
            black_box_violations=5,
            explainability_verified=True,
            explanation_hash="hash_ex",
        )
        assert obj.cert_id == "CAR-EC-custom"
        assert obj.explainability_score == 0.9
        assert obj.explanations_validated == 45
        assert obj.black_box_violations == 5
        assert obj.explainability_verified is True
        assert obj.explanation_hash == "hash_ex"


class TestTenantIsolationCertificationDefaults:
    def test_defaults(self) -> None:
        obj = TenantIsolationCertification()
        assert obj.cert_id.startswith(f"{PREFIX}-TI-")
        assert obj.tenants_validated == 0
        assert obj.isolation_violations == 0
        assert obj.isolation_score == 0.0
        assert obj.tenant_isolation_verified is False
        assert obj.isolation_hash == ""

    def test_custom_values(self) -> None:
        obj = TenantIsolationCertification(
            cert_id="CAR-TI-custom",
            tenants_validated=20,
            isolation_violations=0,
            isolation_score=1.0,
            tenant_isolation_verified=True,
            isolation_hash="hash_ti",
        )
        assert obj.cert_id == "CAR-TI-custom"
        assert obj.tenants_validated == 20
        assert obj.isolation_violations == 0
        assert obj.isolation_score == 1.0
        assert obj.tenant_isolation_verified is True
        assert obj.isolation_hash == "hash_ti"


class TestGovernanceApprovalCertificationDefaults:
    def test_defaults(self) -> None:
        obj = GovernanceApprovalCertification()
        assert obj.cert_id.startswith(f"{PREFIX}-GA-")
        assert obj.governance_gates_passed == 0
        assert obj.governance_gates_total == 0
        assert obj.governance_score == 0.0
        assert obj.governance_verified is False
        assert obj.approval_hash == ""

    def test_custom_values(self) -> None:
        obj = GovernanceApprovalCertification(
            cert_id="CAR-GA-custom",
            governance_gates_passed=3,
            governance_gates_total=5,
            governance_score=0.6,
            governance_verified=False,
            approval_hash="hash_ga",
        )
        assert obj.cert_id == "CAR-GA-custom"
        assert obj.governance_gates_passed == 3
        assert obj.governance_gates_total == 5
        assert obj.governance_score == 0.6
        assert obj.governance_verified is False
        assert obj.approval_hash == "hash_ga"


class TestAutonomousReadinessReportDefaults:
    def test_defaults(self) -> None:
        obj = AutonomousReadinessReport()
        assert obj.report_id.startswith(f"{PREFIX}-")
        assert isinstance(obj.generated_at, datetime)
        assert obj.autonomy_level_assessment is None
        assert obj.deterministic_replay_certification is None
        assert obj.rollback_certification is None
        assert obj.chaos_validation_certification is None
        assert obj.explainability_certification is None
        assert obj.tenant_isolation_certification is None
        assert obj.governance_approval_certification is None
        assert obj.overall_readiness_score == 0.0
        assert obj.certified_level == "NOT_CERTIFIED"
        assert obj.summary == ""

    def test_custom_values(self) -> None:
        ala = AutonomyLevelAssessment(level_score=0.5, current_level="LEVEL_2")
        drc = DeterministicReplayCertification(replay_certification_score=0.6)
        rc = RollbackCertification(rollback_certification_score=0.7)
        cvc = ChaosValidationCertification(chaos_resilience_score=0.8)
        ec = ExplainabilityCertification(explainability_score=0.9)
        tic = TenantIsolationCertification(isolation_score=1.0)
        gac = GovernanceApprovalCertification(governance_score=0.4)

        obj = AutonomousReadinessReport(
            autonomy_level_assessment=ala,
            deterministic_replay_certification=drc,
            rollback_certification=rc,
            chaos_validation_certification=cvc,
            explainability_certification=ec,
            tenant_isolation_certification=tic,
            governance_approval_certification=gac,
            overall_readiness_score=0.7,
            certified_level="LEVEL_2",
            summary="all good",
        )
        assert obj.autonomy_level_assessment is not None
        assert obj.autonomy_level_assessment.level_score == 0.5
        assert obj.deterministic_replay_certification is not None
        assert obj.deterministic_replay_certification.replay_certification_score == 0.6
        assert obj.rollback_certification is not None
        assert obj.rollback_certification.rollback_certification_score == 0.7

    def test_model_dump(self) -> None:
        obj = AutonomousReadinessReport()
        data = obj.model_dump(mode="json")
        assert "report_id" in data
        assert "overall_readiness_score" in data
        assert "certified_level" in data


# ---------------------------------------------------------------------------
# Component: AutonomyLevelAssessor
# ---------------------------------------------------------------------------

class TestAutonomyLevelAssessor:
    def test_run_none(self) -> None:
        assessor = AutonomyLevelAssessor()
        result = assessor.run(None)
        assert result["level_score"] == 0.0
        assert result["current_level"] == "LEVEL_0"
        assert result["assessment_criteria"] == []
        assert result["leveled_up"] is False
        assert len(result["assessment_hash"]) == 64

    def test_run_custom(self) -> None:
        assessor = AutonomyLevelAssessor()
        result = assessor.run({
            "score": 0.75,
            "previous_level": "LEVEL_1",
            "criteria": ["safe", "reliable"],
        })
        assert result["level_score"] == 0.75
        assert result["current_level"] == "LEVEL_3"
        assert "safe" in result["assessment_criteria"]
        assert result["leveled_up"] is True
        assert len(result["assessment_hash"]) == 64

    def test_to_schema(self) -> None:
        assessor = AutonomyLevelAssessor()
        result = assessor.run({"score": 0.5, "previous_level": "LEVEL_0", "criteria": []})
        schema = assessor.to_schema(result)
        assert isinstance(schema, AutonomyLevelAssessment)
        assert schema.level_score == 0.5
        assert schema.current_level == "LEVEL_2"


# ---------------------------------------------------------------------------
# Component: DeterministicReplayCertifier
# ---------------------------------------------------------------------------

class TestDeterministicReplayCertifier:
    def test_run_none(self) -> None:
        certifier = DeterministicReplayCertifier()
        result = certifier.run(None)
        assert result["replay_tests_passed"] == 0
        assert result["replay_tests_total"] == 0
        assert result["replay_certification_score"] == 0.0
        assert result["deterministic_verified"] is False
        assert len(result["replay_hash_chain"]) == 64

    def test_run_custom(self) -> None:
        certifier = DeterministicReplayCertifier()
        result = certifier.run({"passed": 9, "total": 10})
        assert result["replay_tests_passed"] == 9
        assert result["replay_tests_total"] == 10
        assert result["replay_certification_score"] == 0.9
        assert result["deterministic_verified"] is True
        assert len(result["replay_hash_chain"]) == 64

    def test_to_schema(self) -> None:
        certifier = DeterministicReplayCertifier()
        result = certifier.run({"passed": 5, "total": 5})
        schema = certifier.to_schema(result)
        assert isinstance(schema, DeterministicReplayCertification)
        assert schema.replay_certification_score == 1.0
        assert schema.deterministic_verified is True


# ---------------------------------------------------------------------------
# Component: RollbackCertificationEngine
# ---------------------------------------------------------------------------

class TestRollbackCertificationEngine:
    def test_run_none(self) -> None:
        engine = RollbackCertificationEngine()
        result = engine.run(None)
        assert result["rollback_tests_passed"] == 0
        assert result["rollback_tests_total"] == 0
        assert result["rollback_certification_score"] == 0.0
        assert result["rollback_verified"] is False
        assert len(result["safe_rollback_hash"]) == 64

    def test_run_custom(self) -> None:
        engine = RollbackCertificationEngine()
        result = engine.run({"passed": 8, "total": 10})
        assert result["rollback_tests_passed"] == 8
        assert result["rollback_tests_total"] == 10
        assert result["rollback_certification_score"] == 0.8
        assert result["rollback_verified"] is True
        assert len(result["safe_rollback_hash"]) == 64

    def test_to_schema(self) -> None:
        engine = RollbackCertificationEngine()
        result = engine.run({"passed": 3, "total": 5})
        schema = engine.to_schema(result)
        assert isinstance(schema, RollbackCertification)
        assert schema.rollback_certification_score == 0.6
        assert schema.rollback_verified is False


# ---------------------------------------------------------------------------
# Component: ChaosValidationCertifier
# ---------------------------------------------------------------------------

class TestChaosValidationCertifier:
    def test_run_none(self) -> None:
        certifier = ChaosValidationCertifier()
        result = certifier.run(None)
        assert result["chaos_tests_passed"] == 0
        assert result["chaos_tests_total"] == 0
        assert result["chaos_resilience_score"] == 0.0
        assert result["chaos_verified"] is False
        assert len(result["chaos_hash"]) == 64

    def test_run_custom(self) -> None:
        certifier = ChaosValidationCertifier()
        result = certifier.run({"passed": 10, "total": 10})
        assert result["chaos_tests_passed"] == 10
        assert result["chaos_tests_total"] == 10
        assert result["chaos_resilience_score"] == 1.0
        assert result["chaos_verified"] is True
        assert len(result["chaos_hash"]) == 64

    def test_to_schema(self) -> None:
        certifier = ChaosValidationCertifier()
        result = certifier.run({"passed": 1, "total": 10})
        schema = certifier.to_schema(result)
        assert isinstance(schema, ChaosValidationCertification)
        assert schema.chaos_resilience_score == 0.1
        assert schema.chaos_verified is False


# ---------------------------------------------------------------------------
# Component: ExplainabilityCertifier
# ---------------------------------------------------------------------------

class TestExplainabilityCertifier:
    def test_run_none(self) -> None:
        certifier = ExplainabilityCertifier()
        result = certifier.run(None)
        assert result["explainability_score"] == 0.0
        assert result["explanations_validated"] == 0
        assert result["black_box_violations"] == 0
        assert result["explainability_verified"] is False
        assert len(result["explanation_hash"]) == 64

    def test_run_custom(self) -> None:
        certifier = ExplainabilityCertifier()
        result = certifier.run({"validated": 9, "violations": 1})
        assert result["explainability_score"] == 0.9
        assert result["explanations_validated"] == 9
        assert result["black_box_violations"] == 1
        assert result["explainability_verified"] is False  # score >= 0.8 but violations > 0

    def test_run_clean(self) -> None:
        certifier = ExplainabilityCertifier()
        result = certifier.run({"validated": 10, "violations": 0})
        assert result["explainability_score"] == 1.0
        assert result["explainability_verified"] is True

    def test_to_schema(self) -> None:
        certifier = ExplainabilityCertifier()
        result = certifier.run({"validated": 5, "violations": 0})
        schema = certifier.to_schema(result)
        assert isinstance(schema, ExplainabilityCertification)
        assert schema.explainability_score == 1.0
        assert schema.explainability_verified is True


# ---------------------------------------------------------------------------
# Component: TenantIsolationCertifier
# ---------------------------------------------------------------------------

class TestTenantIsolationCertifier:
    def test_run_none(self) -> None:
        certifier = TenantIsolationCertifier()
        result = certifier.run(None)
        assert result["tenants_validated"] == 0
        assert result["isolation_violations"] == 0
        assert result["isolation_score"] == 0.0
        assert result["tenant_isolation_verified"] is False
        assert len(result["isolation_hash"]) == 64

    def test_run_custom(self) -> None:
        certifier = TenantIsolationCertifier()
        result = certifier.run({"validated": 9, "violations": 1})
        assert result["tenants_validated"] == 9
        assert result["isolation_violations"] == 1
        assert result["isolation_score"] == 0.9
        assert result["tenant_isolation_verified"] is False  # violations > 0

    def test_to_schema(self) -> None:
        certifier = TenantIsolationCertifier()
        result = certifier.run({"validated": 5, "violations": 0})
        schema = certifier.to_schema(result)
        assert isinstance(schema, TenantIsolationCertification)
        assert schema.isolation_score == 1.0
        assert schema.tenant_isolation_verified is True


# ---------------------------------------------------------------------------
# Component: GovernanceApprovalCertifier
# ---------------------------------------------------------------------------

class TestGovernanceApprovalCertifier:
    def test_run_none(self) -> None:
        certifier = GovernanceApprovalCertifier()
        result = certifier.run(None)
        assert result["governance_gates_passed"] == 0
        assert result["governance_gates_total"] == 0
        assert result["governance_score"] == 0.0
        assert result["governance_verified"] is False
        assert len(result["approval_hash"]) == 64

    def test_run_custom(self) -> None:
        certifier = GovernanceApprovalCertifier()
        result = certifier.run({"passed": 4, "total": 5})
        assert result["governance_gates_passed"] == 4
        assert result["governance_gates_total"] == 5
        assert result["governance_score"] == 0.8
        assert result["governance_verified"] is True
        assert len(result["approval_hash"]) == 64

    def test_to_schema(self) -> None:
        certifier = GovernanceApprovalCertifier()
        result = certifier.run({"passed": 2, "total": 5})
        schema = certifier.to_schema(result)
        assert isinstance(schema, GovernanceApprovalCertification)
        assert schema.governance_score == 0.4
        assert schema.governance_verified is False


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

def _build_full_data() -> dict:
    return {
        "autonomy": {"score": 0.85, "previous_level": "LEVEL_0", "criteria": ["a"]},
        "replay": {"passed": 9, "total": 10},
        "rollback": {"passed": 8, "total": 10},
        "chaos": {"passed": 7, "total": 10},
        "explainability": {"validated": 10, "violations": 0},
        "tenant": {"validated": 10, "violations": 0},
        "governance": {"passed": 4, "total": 5},
    }


class TestEngineSingleton:
    def test_same_instance(self) -> None:
        a = AutonomousReadinessEngine.get_instance()
        b = AutonomousReadinessEngine.get_instance()
        assert a is b

    def test_reset_instance(self) -> None:
        AutonomousReadinessEngine.reset_instance()
        a = AutonomousReadinessEngine.get_instance()
        AutonomousReadinessEngine.reset_instance()
        b = AutonomousReadinessEngine.get_instance()
        assert a is not b

    def test_thread_safety(self) -> None:
        AutonomousReadinessEngine.reset_instance()
        instances = []

        def get_it() -> None:
            instances.append(AutonomousReadinessEngine.get_instance())

        threads = [threading.Thread(target=get_it) for _ in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        first = instances[0]
        for inst in instances:
            assert inst is first


class TestEngineAssess:
    def test_assess_empty(self) -> None:
        AutonomousReadinessEngine.reset_instance()
        engine = AutonomousReadinessEngine.get_instance()
        report = engine.assess(None)
        assert isinstance(report, AutonomousReadinessReport)
        assert report.overall_readiness_score == 0.0
        assert report.certified_level == "LEVEL_0"

    def test_assess_full(self) -> None:
        AutonomousReadinessEngine.reset_instance()
        engine = AutonomousReadinessEngine.get_instance()
        report = engine.assess(_build_full_data())
        assert report.overall_readiness_score > 0.7
        assert report.certified_level != "NOT_CERTIFIED"

    def test_report_id_format(self) -> None:
        AutonomousReadinessEngine.reset_instance()
        engine = AutonomousReadinessEngine.get_instance()
        report = engine.assess({})
        assert report.report_id.startswith(f"{PREFIX}-")
        parts = report.report_id.split("-")
        assert len(parts) == 4  # CAR-YYYYMMDD-HHMMSS-8hex

    def test_determinism(self) -> None:
        AutonomousReadinessEngine.reset_instance()
        data = _build_full_data()
        engine = AutonomousReadinessEngine.get_instance()
        r1 = engine.assess(copy.deepcopy(data))
        r2 = engine.assess(copy.deepcopy(data))
        assert r1.overall_readiness_score == r2.overall_readiness_score
        assert r1.certified_level == r2.certified_level


# ---------------------------------------------------------------------------
# Autonomy level assessment - all 5 levels
# ---------------------------------------------------------------------------

class TestAutonomyLevelThresholds:
    def test_level_0(self) -> None:
        assessor = AutonomyLevelAssessor()
        result = assessor.run({"score": 0.0, "previous_level": "LEVEL_0", "criteria": []})
        assert result["current_level"] == "LEVEL_0"
        assert result["leveled_up"] is False

    def test_level_1(self) -> None:
        assessor = AutonomyLevelAssessor()
        result = assessor.run({"score": 0.25, "previous_level": "LEVEL_0", "criteria": []})
        assert result["current_level"] == "LEVEL_1"
        assert result["leveled_up"] is True

    def test_level_2(self) -> None:
        assessor = AutonomyLevelAssessor()
        result = assessor.run({"score": 0.45, "previous_level": "LEVEL_0", "criteria": []})
        assert result["current_level"] == "LEVEL_2"

    def test_level_3(self) -> None:
        assessor = AutonomyLevelAssessor()
        result = assessor.run({"score": 0.65, "previous_level": "LEVEL_0", "criteria": []})
        assert result["current_level"] == "LEVEL_3"

    def test_level_4(self) -> None:
        assessor = AutonomyLevelAssessor()
        result = assessor.run({"score": 0.9, "previous_level": "LEVEL_0", "criteria": []})
        assert result["current_level"] == "LEVEL_4"

    def test_level_boundary_0_1(self) -> None:
        assessor = AutonomyLevelAssessor()
        result = assessor.run({"score": 0.19999, "previous_level": "LEVEL_0", "criteria": []})
        assert result["current_level"] == "LEVEL_0"
        result2 = assessor.run({"score": 0.2, "previous_level": "LEVEL_0", "criteria": []})
        assert result2["current_level"] == "LEVEL_1"


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestReporter:
    @pytest.fixture(autouse=True)
    def setup(self) -> None:
        AutonomousReadinessEngine.reset_instance()
        engine = AutonomousReadinessEngine.get_instance()
        self.report = engine.assess(_build_full_data())
        self.tmpdir = tempfile.mkdtemp()
        self.reporter = AutonomousReadinessReporter(output_dir=self.tmpdir)

    def test_export_json(self) -> None:
        filepath = self.reporter.export_json(self.report)
        assert os.path.exists(filepath)
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert "report_id" in data
        assert data["report_id"].startswith(f"{PREFIX}-")

    def test_export_markdown(self) -> None:
        filepath = self.reporter.export_markdown(self.report)
        assert os.path.exists(filepath)
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        assert "AutonomousReadiness Simulation Report" in content
        assert "Autonomy Level Assessment" in content
        assert "Deterministic Replay Certification" in content
        assert "Rollback Certification" in content
        assert "Chaos Validation Certification" in content
        assert "Explainability Certification" in content
        assert "Tenant Isolation Certification" in content
        assert "Governance Approval Certification" in content

    def test_export_html(self) -> None:
        filepath = self.reporter.export_html(self.report)
        assert os.path.exists(filepath)
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        assert "AutonomousReadiness Simulation Report" in content
        assert "<html" in content
        assert "</html>" in content

    def test_export_grafana(self) -> None:
        filepath = self.reporter.export_grafana(self.report)
        assert os.path.exists(filepath)
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert "dashboard" in data
        assert data["dashboard"]["title"] == "Autonomous Readiness Certification Dashboard"
        assert "panels" in data["dashboard"]
        assert len(data["dashboard"]["panels"]) == 8

    def test_grafana_dashboard_title(self) -> None:
        filepath = self.reporter.export_grafana(self.report)
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert data["dashboard"]["title"] == "Autonomous Readiness Certification Dashboard"

    def test_grafana_dashboard_panels(self) -> None:
        filepath = self.reporter.export_grafana(self.report)
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        panels = data["dashboard"]["panels"]
        titles = {p["title"] for p in panels}
        expected = {
            "Autonomy Level Assessment",
            "Deterministic Replay Certification",
            "Rollback Certification",
            "Chaos Validation Certification",
            "Explainability Certification",
            "Tenant Isolation Certification",
            "Governance Approval Certification",
            "Overall Readiness Score",
        }
        assert titles == expected
        for panel in panels:
            assert panel["type"] == "gauge"
            assert panel["max"] == 100
            assert 0 <= panel["value"] <= 100

    def test_grafana_dashboard_values(self) -> None:
        filepath = self.reporter.export_grafana(self.report)
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        overall_panel = data["dashboard"]["panels"][-1]
        assert overall_panel["title"] == "Overall Readiness Score"
        assert overall_panel["value"] > 0


# ---------------------------------------------------------------------------
# Certification is revocable (reset_instance clears certs)
# ---------------------------------------------------------------------------

class TestCertificationRevocation:
    def test_reset_clears_state(self) -> None:
        AutonomousReadinessEngine.reset_instance()
        engine1 = AutonomousReadinessEngine.get_instance()
        report1 = engine1.assess(_build_full_data())
        assert report1.overall_readiness_score > 0.0

        AutonomousReadinessEngine.reset_instance()
        engine2 = AutonomousReadinessEngine.get_instance()
        report2 = engine2.assess(None)
        assert report2.overall_readiness_score == 0.0
        assert report2.certified_level == "LEVEL_0"


# ---------------------------------------------------------------------------
# SHA-256 cert hashes
# ---------------------------------------------------------------------------

class TestSHA256Hashes:
    def test_cert_hashes_are_sha256(self) -> None:
        assessor = AutonomyLevelAssessor()
        result = assessor.run({"score": 0.5, "previous_level": "LEVEL_0", "criteria": []})
        h = result["assessment_hash"]
        assert len(h) == 64
        assert all(c in "0123456789abcdef" for c in h)
        # Verify it's actually SHA-256
        expected = hashlib.sha256(
            json.dumps(
                {"score": 0.5, "current_level": "LEVEL_2", "criteria": []},
                sort_keys=True,
            ).encode()
        ).hexdigest()
        assert h == expected

    def test_replay_hash_is_sha256(self) -> None:
        certifier = DeterministicReplayCertifier()
        result = certifier.run({"passed": 5, "total": 10})
        h = result["replay_hash_chain"]
        assert len(h) == 64
        assert all(c in "0123456789abcdef" for c in h)

    def test_rollback_hash_is_sha256(self) -> None:
        engine = RollbackCertificationEngine()
        result = engine.run({"passed": 5, "total": 10})
        h = result["safe_rollback_hash"]
        assert len(h) == 64
        assert all(c in "0123456789abcdef" for c in h)


# ---------------------------------------------------------------------------
# Prefix test
# ---------------------------------------------------------------------------

class TestPrefix:
    def test_prefix_is_car(self) -> None:
        assert PREFIX == "CAR"

    def test_all_cert_ids_have_prefix(self) -> None:
        ala = AutonomyLevelAssessment()
        drc = DeterministicReplayCertification()
        rc = RollbackCertification()
        cvc = ChaosValidationCertification()
        ec = ExplainabilityCertification()
        tic = TenantIsolationCertification()
        gac = GovernanceApprovalCertification()
        ar = AutonomousReadinessReport()

        assert ala.assessment_id.startswith("CAR-AL-")
        assert drc.cert_id.startswith("CAR-DR-")
        assert rc.cert_id.startswith("CAR-RC-")
        assert cvc.cert_id.startswith("CAR-CV-")
        assert ec.cert_id.startswith("CAR-EC-")
        assert tic.cert_id.startswith("CAR-TI-")
        assert gac.cert_id.startswith("CAR-GA-")
        assert ar.report_id.startswith("CAR-")


# ---------------------------------------------------------------------------
# List isolation
# ---------------------------------------------------------------------------

class TestListIsolation:
    def test_assessment_criteria_isolation(self) -> None:
        a = AutonomyLevelAssessment(assessment_criteria=["a"])
        b = AutonomyLevelAssessment(assessment_criteria=["b"])
        assert a.assessment_criteria != b.assessment_criteria
        a.assessment_criteria.append("c")
        assert "c" not in b.assessment_criteria

    def test_assessment_criteria_default_isolation(self) -> None:
        a = AutonomyLevelAssessment()
        b = AutonomyLevelAssessment()
        a.assessment_criteria.append("x")
        assert "x" not in b.assessment_criteria
