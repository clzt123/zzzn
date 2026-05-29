"""tests/unit/test_governance_audit.py — tests for auto governance audit"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from governance.audit.schemas import (
    AuditReport,
    AuditRule,
    AuditSeverity,
    CrossLayerImportViolation,
    GovernancePolicyDrift,
    MissingRollbackDoc,
    ObservabilityGap,
    SchemaViolation,
    UnversionedPrompt,
    UntypedPayload,
)
from governance.audit.schema_checker import SchemaViolationChecker
from governance.audit.cross_layer import CrossLayerImportDetector
from governance.audit.observability import ObservabilityGapDetector
from governance.audit.rollback_doc import RollbackDocChecker
from governance.audit.prompt_version import PromptVersionChecker
from governance.audit.untyped_payload import UntypedPayloadDetector
from governance.audit.policy_drift import PolicyDriftDetector
from governance.audit.engine import GovernanceAuditEngine
from governance.audit.reporter import AuditReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestAuditSchemas:
    def test_audit_rule_defaults(self):
        rule = AuditRule(rule_id="R1", name="Test Rule", description="A test rule")
        assert rule.severity == AuditSeverity.MEDIUM
        assert rule.category == "general"
        assert rule.enabled is True

    def test_audit_severity_values(self):
        assert AuditSeverity.CRITICAL == "critical"
        assert AuditSeverity.HIGH == "high"
        assert AuditSeverity.MEDIUM == "medium"
        assert AuditSeverity.LOW == "low"

    def test_schema_violation_defaults(self):
        v = SchemaViolation(
            file_path="test.py",
            violation_type="missing_version",
            message="No version found",
        )
        assert v.severity == AuditSeverity.HIGH
        assert v.line_number is None

    def test_cross_layer_violation_defaults(self):
        v = CrossLayerImportViolation(
            source_file="domain/model.py",
            target_module="services.llm",
            import_statement="from services.llm import LLMService",
            violation_rule="Domain must not import from Services",
        )
        assert v.severity == AuditSeverity.CRITICAL

    def test_audit_report_version(self):
        report = AuditReport(report_id="AUDIT-001")
        assert report.__version__ == "1.0.0"

    def test_audit_report_defaults(self):
        report = AuditReport(report_id="AUDIT-001")
        assert report.total_violations == 0
        assert report.schema_violations == []
        assert report.cross_layer_violations == []


# ---------------------------------------------------------------------------
# Schema Checker
# ---------------------------------------------------------------------------

class TestSchemaViolationChecker:
    def test_check_invalid_file(self):
        checker = SchemaViolationChecker()
        violations = checker.check_file("nonexistent.py")
        assert violations == []

    def test_check_empty_python_file(self):
        checker = SchemaViolationChecker()
        with tempfile.NamedTemporaryFile(suffix=".py", mode="w", delete=False, encoding="utf-8") as f:
            f.write("")
            tmp_path = f.name
        try:
            violations = checker.check_file(tmp_path)
            assert not any(v.violation_type == "deprecated_pattern" for v in violations)
        finally:
            os.unlink(tmp_path)

    def test_check_syntax_error_file(self):
        checker = SchemaViolationChecker()
        with tempfile.NamedTemporaryFile(suffix=".py", mode="w", delete=False, encoding="utf-8") as f:
            f.write("def broken(")
            tmp_path = f.name
        try:
            violations = checker.check_file(tmp_path)
            assert any(v.violation_type == "deprecated_pattern" for v in violations)
        finally:
            os.unlink(tmp_path)


# ---------------------------------------------------------------------------
# Cross-Layer Detector
# ---------------------------------------------------------------------------

class TestCrossLayerImportDetector:
    def test_no_violations_in_empty_file(self):
        detector = CrossLayerImportDetector()
        with tempfile.NamedTemporaryFile(suffix=".py", mode="w", delete=False, encoding="utf-8") as f:
            f.write("# just a comment")
            tmp_path = f.name
        try:
            violations = detector.check_file(tmp_path)
            assert violations == []
        finally:
            os.unlink(tmp_path)

    def test_detects_forbidden_import(self):
        detector = CrossLayerImportDetector()
        with tempfile.TemporaryDirectory() as tmpdir:
            domain_dir = os.path.join(tmpdir, "domain")
            os.makedirs(domain_dir, exist_ok=True)
            model_file = os.path.join(domain_dir, "model.py")
            with open(model_file, "w", encoding="utf-8") as f:
                f.write("from services.llm import LLMService\n")
            violations = detector.check_file(model_file)
            assert len(violations) > 0
            assert violations[0].severity == AuditSeverity.CRITICAL

    def test_allows_valid_import(self):
        detector = CrossLayerImportDetector()
        with tempfile.TemporaryDirectory() as tmpdir:
            orchestrators_dir = os.path.join(tmpdir, "orchestrators")
            os.makedirs(orchestrators_dir, exist_ok=True)
            orch_file = os.path.join(orchestrators_dir, "main.py")
            with open(orch_file, "w", encoding="utf-8") as f:
                f.write("from services.llm import LLMService\n")
            violations = detector.check_file(orch_file)
            assert violations == []


# ---------------------------------------------------------------------------
# Observability Gap Detector
# ---------------------------------------------------------------------------

class TestObservabilityGapDetector:
    def test_empty_file(self):
        detector = ObservabilityGapDetector()
        with tempfile.NamedTemporaryFile(suffix=".py", mode="w", delete=False, encoding="utf-8") as f:
            f.write("")
            tmp_path = f.name
        try:
            gaps = detector.check_file(tmp_path)
            assert gaps == []
        finally:
            os.unlink(tmp_path)

    def test_function_without_logging(self):
        detector = ObservabilityGapDetector()
        with tempfile.NamedTemporaryFile(suffix=".py", mode="w", delete=False, encoding="utf-8") as f:
            f.write("def process(data):\n    return data * 2\n")
            tmp_path = f.name
        try:
            gaps = detector.check_file(tmp_path)
            assert any(g.function_name == "process" for g in gaps)
        finally:
            os.unlink(tmp_path)

    def test_function_with_logging(self):
        detector = ObservabilityGapDetector()
        with tempfile.NamedTemporaryFile(suffix=".py", mode="w", delete=False, encoding="utf-8") as f:
            f.write(
                "import logging\n"
                "logger = logging.getLogger(__name__)\n"
                "def process(data):\n"
                "    logger.info('processing')\n"
                "    return data * 2\n"
            )
            tmp_path = f.name
        try:
            gaps = detector.check_file(tmp_path)
            assert not any(g.function_name == "process" for g in gaps)
        finally:
            os.unlink(tmp_path)


# ---------------------------------------------------------------------------
# Rollback Doc Checker
# ---------------------------------------------------------------------------

class TestRollbackDocChecker:
    def test_missing_rollback_docs(self):
        checker = RollbackDocChecker()
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create module dirs without runbooks
            eval_dir = os.path.join(tmpdir, "evaluation")
            os.makedirs(eval_dir, exist_ok=True)
            ops_dir = os.path.join(tmpdir, "operations")
            os.makedirs(ops_dir, exist_ok=True)
            missing = checker.check(tmpdir)
            assert len(missing) >= 2

    def test_present_rollback_docs(self):
        checker = RollbackDocChecker()
        with tempfile.TemporaryDirectory() as tmpdir:
            eval_dir = os.path.join(tmpdir, "evaluation")
            os.makedirs(eval_dir, exist_ok=True)
            runbooks_dir = os.path.join(tmpdir, "production", "runbooks")
            os.makedirs(runbooks_dir, exist_ok=True)
            # Only create the evaluation runbook
            runbook_file = os.path.join(runbooks_dir, "evaluation-rollback.md")
            with open(runbook_file, "w", encoding="utf-8") as f:
                f.write("# Rollback\n")
            missing = checker.check(tmpdir)
            assert not any(m.module_name == "evaluation" for m in missing)


# ---------------------------------------------------------------------------
# Prompt Version Checker
# ---------------------------------------------------------------------------

class TestPromptVersionChecker:
    def test_no_prompts_dir(self):
        checker = PromptVersionChecker()
        with tempfile.TemporaryDirectory() as tmpdir:
            unversioned = checker.check(tmpdir)
            assert unversioned == []

    def test_unversioned_prompt(self):
        checker = PromptVersionChecker()
        with tempfile.TemporaryDirectory() as tmpdir:
            prompts_dir = os.path.join(tmpdir, "prompts")
            os.makedirs(prompts_dir, exist_ok=True)
            prompt_file = os.path.join(prompts_dir, "greeting.txt")
            with open(prompt_file, "w", encoding="utf-8") as f:
                f.write("Hello, {name}!")
            unversioned = checker.check(tmpdir)
            assert len(unversioned) == 1
            assert unversioned[0].prompt_name == "greeting"

    def test_versioned_prompt(self):
        checker = PromptVersionChecker()
        with tempfile.TemporaryDirectory() as tmpdir:
            prompts_dir = os.path.join(tmpdir, "prompts")
            os.makedirs(prompts_dir, exist_ok=True)
            prompt_file = os.path.join(prompts_dir, "greeting.txt")
            with open(prompt_file, "w", encoding="utf-8") as f:
                f.write("Hello, {name}!\n__version__ = '1.0.0'\n")
            unversioned = checker.check(tmpdir)
            assert len(unversioned) == 0


# ---------------------------------------------------------------------------
# Untyped Payload Detector
# ---------------------------------------------------------------------------

class TestUntypedPayloadDetector:
    def test_no_violations(self):
        detector = UntypedPayloadDetector()
        with tempfile.NamedTemporaryFile(suffix=".py", mode="w", delete=False, encoding="utf-8") as f:
            f.write("def process(data: dict) -> str:\n    return str(data)\n")
            tmp_path = f.name
        try:
            violations = detector.check_file(tmp_path)
            assert len(violations) > 0
        finally:
            os.unlink(tmp_path)

    def test_pydantic_param(self):
        detector = UntypedPayloadDetector()
        with tempfile.NamedTemporaryFile(suffix=".py", mode="w", delete=False, encoding="utf-8") as f:
            f.write(
                "from pydantic import BaseModel\n"
                "class Payload(BaseModel):\n"
                "    pass\n"
                "def process(data: Payload) -> str:\n"
                "    return str(data)\n"
            )
            tmp_path = f.name
        try:
            violations = detector.check_file(tmp_path)
            assert not any(v.parameter_name == "data" for v in violations)
        finally:
            os.unlink(tmp_path)


# ---------------------------------------------------------------------------
# Policy Drift Detector
# ---------------------------------------------------------------------------

class TestPolicyDriftDetector:
    def test_no_drift(self):
        detector = PolicyDriftDetector()
        result = detector.detect("timeout_slo", "5000", "5000", drift_threshold_pct=5.0)
        assert result is None

    def test_drift_detected(self):
        detector = PolicyDriftDetector()
        result = detector.detect("timeout_slo", "5000", "8000", drift_threshold_pct=5.0)
        assert result is not None
        assert result.drift_pct == 60.0

    def test_drift_within_threshold(self):
        detector = PolicyDriftDetector()
        result = detector.detect("timeout_slo", "5000", "5100", drift_threshold_pct=5.0)
        assert result is None

    def test_detect_all(self):
        detector = PolicyDriftDetector()
        results = detector.detect_all(
            policies={
                "slo_a": ("100", "105"),
                "slo_b": ("50", "80"),
            },
            drift_threshold_pct=3.0,
        )
        assert len(results) == 2

    def test_non_numeric_drift(self):
        detector = PolicyDriftDetector()
        result = detector.detect("version", "1.0.0", "2.0.0")
        assert result is not None
        assert result.drift_pct == 100.0


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestGovernanceAuditEngine:
    def test_singleton(self):
        engine1 = GovernanceAuditEngine.get_instance(".")
        engine2 = GovernanceAuditEngine.get_instance(".")
        assert engine1 is engine2
        GovernanceAuditEngine.reset_instance()

    def test_singleton_reset(self):
        engine1 = GovernanceAuditEngine.get_instance(".")
        GovernanceAuditEngine.reset_instance()
        engine2 = GovernanceAuditEngine.get_instance(".")
        assert engine1 is not engine2
        GovernanceAuditEngine.reset_instance()

    def test_run_generates_report(self):
        engine = GovernanceAuditEngine(project_root=".")
        report = engine.run(source_dirs=["common"])  # common exists and should be safe
        assert isinstance(report, AuditReport)
        assert report.report_id.startswith("AUDIT-")
        assert len(report.rules_checked) > 0
        GovernanceAuditEngine.reset_instance()

    def test_custom_rules(self):
        custom_rules = [
            AuditRule(rule_id="CUSTOM-1", name="Custom Check", description="Test", severity=AuditSeverity.LOW, category="test"),
        ]
        engine = GovernanceAuditEngine(project_root=".", rules=custom_rules)
        report = engine.run(source_dirs=["common"])
        assert "CUSTOM-1" in report.rules_checked
        GovernanceAuditEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestAuditReporter:
    def test_export_json(self):
        report = AuditReport(report_id="AUDIT-TEST-001")
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = AuditReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "AUDIT-TEST-001"

    def test_export_markdown(self):
        report = AuditReport(
            report_id="AUDIT-TEST-002",
            summary="All checks passed.",
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = AuditReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "AUDIT-TEST-002" in content
            assert "All checks passed" in content

    def test_export_with_violations(self):
        report = AuditReport(
            report_id="AUDIT-TEST-003",
            cross_layer_violations=[
                CrossLayerImportViolation(
                    source_file="domain/test.py",
                    target_module="services.llm",
                    import_statement="from services.llm import LLMService",
                    violation_rule="Domain must not import from Services",
                )
            ],
            total_violations=1,
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = AuditReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "domain/test.py" in content
            assert "services.llm" in content
