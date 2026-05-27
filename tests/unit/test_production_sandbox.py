from __future__ import annotations

import json
import os
import tempfile
import threading

import pytest

from learning.production_sandbox.schemas import (
    AdaptivePromptLineage,
    BoundedLearningControl,
    LearningApprovalWorkflow,
    PolicyEvolutionGovernance,
    ProductionSandboxReport,
    ReplayVerification,
    RollbackVerification,
    TenantIsolationEnforcement,
)
from learning.production_sandbox.learning_approval import LearningApprovalWorkflowEngine
from learning.production_sandbox.policy_evolution import PolicyEvolutionGovernanceEngine
from learning.production_sandbox.prompt_lineage import AdaptivePromptLineageTracker
from learning.production_sandbox.replay_verifier import ReplayVerificationEngine
from learning.production_sandbox.rollback_verifier import RollbackVerificationEngine
from learning.production_sandbox.tenant_enforcer import TenantIsolationEnforcer
from learning.production_sandbox.bounded_controller import BoundedLearningController
from learning.production_sandbox.engine import ProductionSandboxEngine, PREFIX
from learning.production_sandbox.reporter import ProductionSandboxReporter


# ---------------------------------------------------------------------------
# Schema default tests
# ---------------------------------------------------------------------------

class TestLearningApprovalWorkflowDefaults:
    def test_defaults(self):
        obj = LearningApprovalWorkflow(approval_id="LPS-LA-test")
        assert obj.pending_approvals == 0
        assert obj.approved_count == 0
        assert obj.approval_rate == 0.0
        assert obj.approval_states == []
        assert obj.approval_hash == ""

    def test_custom_values(self):
        obj = LearningApprovalWorkflow(
            approval_id="LPS-LA-001",
            pending_approvals=5,
            approved_count=10,
            approval_rate=0.67,
            approval_states=["pending", "approved"],
            approval_hash="abc123",
        )
        assert obj.pending_approvals == 5
        assert obj.approved_count == 10
        assert obj.approval_rate == 0.67
        assert len(obj.approval_states) == 2
        assert obj.approval_hash == "abc123"

    def test_version_present(self):
        obj = LearningApprovalWorkflow(approval_id="LPS-LA-v")
        assert obj.__version__ == "1.0.0"


class TestPolicyEvolutionGovernanceDefaults:
    def test_defaults(self):
        obj = PolicyEvolutionGovernance(governance_id="LPS-PE-test")
        assert obj.policy_versions == []
        assert obj.evolution_fitness == 0.0
        assert obj.policy_hash_chain == ""
        assert obj.governance_approved is False
        assert obj.version_count == 0

    def test_custom_values(self):
        obj = PolicyEvolutionGovernance(
            governance_id="LPS-PE-001",
            policy_versions=["v1", "v2"],
            evolution_fitness=0.85,
            policy_hash_chain="hash123",
            governance_approved=True,
            version_count=2,
        )
        assert obj.evolution_fitness == 0.85
        assert obj.governance_approved is True
        assert obj.version_count == 2

    def test_version_present(self):
        obj = PolicyEvolutionGovernance(governance_id="LPS-PE-v")
        assert obj.__version__ == "1.0.0"


class TestAdaptivePromptLineageDefaults:
    def test_defaults(self):
        obj = AdaptivePromptLineage(lineage_id="LPS-AP-test")
        assert obj.prompt_versions == []
        assert obj.lineage_hash == ""
        assert obj.lineage_depth == 0
        assert obj.lineage_verified is False
        assert obj.parent_prompt_hash == ""

    def test_custom_values(self):
        obj = AdaptivePromptLineage(
            lineage_id="LPS-AP-001",
            prompt_versions=["pv1", "pv2", "pv3"],
            lineage_hash="lh123",
            lineage_depth=3,
            lineage_verified=True,
            parent_prompt_hash="pph123",
        )
        assert obj.lineage_depth == 3
        assert obj.lineage_verified is True
        assert obj.parent_prompt_hash == "pph123"

    def test_version_present(self):
        obj = AdaptivePromptLineage(lineage_id="LPS-AP-v")
        assert obj.__version__ == "1.0.0"


class TestReplayVerificationDefaults:
    def test_defaults(self):
        obj = ReplayVerification(verification_id="LPS-RV-test")
        assert obj.replay_attempts == 0
        assert obj.replay_success_rate == 0.0
        assert obj.replay_hash_chain == ""
        assert obj.deterministic_verified is False
        assert obj.replay_steps == []

    def test_custom_values(self):
        obj = ReplayVerification(
            verification_id="LPS-RV-001",
            replay_attempts=3,
            replay_success_rate=0.95,
            replay_hash_chain="rhc123",
            deterministic_verified=True,
            replay_steps=["step1", "step2"],
        )
        assert obj.replay_attempts == 3
        assert obj.replay_success_rate == 0.95
        assert obj.deterministic_verified is True

    def test_version_present(self):
        obj = ReplayVerification(verification_id="LPS-RV-v")
        assert obj.__version__ == "1.0.0"


class TestRollbackVerificationDefaults:
    def test_defaults(self):
        obj = RollbackVerification(verification_id="LPS-RB-test")
        assert obj.rollback_attempts == 0
        assert obj.rollback_success_rate == 0.0
        assert obj.rollback_hash == ""
        assert obj.rollback_safe is True
        assert obj.rollback_states == []

    def test_custom_values(self):
        obj = RollbackVerification(
            verification_id="LPS-RB-001",
            rollback_attempts=2,
            rollback_success_rate=0.5,
            rollback_hash="rbhash",
            rollback_safe=False,
            rollback_states=["before", "after"],
        )
        assert obj.rollback_attempts == 2
        assert obj.rollback_success_rate == 0.5
        assert obj.rollback_safe is False

    def test_version_present(self):
        obj = RollbackVerification(verification_id="LPS-RB-v")
        assert obj.__version__ == "1.0.0"


class TestTenantIsolationEnforcementDefaults:
    def test_defaults(self):
        obj = TenantIsolationEnforcement(enforcement_id="LPS-TI-test")
        assert obj.tenant_ids == []
        assert obj.isolation_verified is True
        assert obj.cross_tenant_leaks == 0
        assert obj.isolation_hash == ""
        assert obj.enforcement_level == "STRICT"

    def test_custom_values(self):
        obj = TenantIsolationEnforcement(
            enforcement_id="LPS-TI-001",
            tenant_ids=["t1", "t2"],
            isolation_verified=False,
            cross_tenant_leaks=1,
            isolation_hash="ih123",
            enforcement_level="MODERATE",
        )
        assert obj.isolation_verified is False
        assert obj.cross_tenant_leaks == 1
        assert obj.enforcement_level == "MODERATE"

    def test_version_present(self):
        obj = TenantIsolationEnforcement(enforcement_id="LPS-TI-v")
        assert obj.__version__ == "1.0.0"


class TestBoundedLearningControlDefaults:
    def test_defaults(self):
        obj = BoundedLearningControl(control_id="LPS-BL-test")
        assert obj.autonomy_level == "SUPERVISED"
        assert obj.learning_bounds == []
        assert obj.bound_violations == 0
        assert obj.is_bounded is True
        assert obj.control_hash == ""

    def test_custom_values(self):
        obj = BoundedLearningControl(
            control_id="LPS-BL-001",
            autonomy_level="AUTONOMOUS",
            learning_bounds=["bound1", "bound2"],
            bound_violations=3,
            is_bounded=False,
            control_hash="ch123",
        )
        assert obj.autonomy_level == "AUTONOMOUS"
        assert obj.bound_violations == 3
        assert obj.is_bounded is False

    def test_version_present(self):
        obj = BoundedLearningControl(control_id="LPS-BL-v")
        assert obj.__version__ == "1.0.0"


class TestProductionSandboxReportDefaults:
    def test_minimal_report(self):
        from datetime import datetime
        now = datetime.utcnow()
        obj = ProductionSandboxReport(report_id="LPS-20260101-120000-abcdef01", generated_at=now)
        assert obj.learning_approval_workflow is None
        assert obj.overall_sandbox_score == 0.0
        assert obj.summary == ""


# ---------------------------------------------------------------------------
# Component tests
# ---------------------------------------------------------------------------

class TestLearningApprovalWorkflowEngine:
    def test_run_defaults(self):
        engine = LearningApprovalWorkflowEngine()
        result = engine.run()
        assert "approval_id" in result
        assert result["approval_id"].startswith("LPS-LA-")
        assert result["pending_approvals"] == 0
        assert result["approved_count"] == 0
        assert result["approval_rate"] == 0.0

    def test_run_computes_approval_rate(self):
        engine = LearningApprovalWorkflowEngine()
        result = engine.run({"pending_approvals": 5, "approved_count": 15})
        assert result["approval_rate"] == 0.75

    def test_run_accepts_provided_rate(self):
        engine = LearningApprovalWorkflowEngine()
        result = engine.run({"pending_approvals": 5, "approved_count": 5, "approval_rate": 0.42})
        assert result["approval_rate"] == 0.42

    def test_to_schema(self):
        engine = LearningApprovalWorkflowEngine()
        result = engine.run({"approval_id": "LPS-LA-test", "pending_approvals": 3, "approved_count": 7})
        schema = engine.to_schema(result)
        assert isinstance(schema, LearningApprovalWorkflow)
        assert schema.approval_id == "LPS-LA-test"
        assert schema.approval_rate == 0.7


class TestPolicyEvolutionGovernanceEngine:
    def test_run_defaults(self):
        engine = PolicyEvolutionGovernanceEngine()
        result = engine.run()
        assert result["governance_id"].startswith("LPS-PE-")
        assert len(result["policy_versions"]) == 3
        assert len(result["policy_hash_chain"]) == 64  # sha256 hex

    def test_run_chain_hashes_policy_versions(self):
        engine = PolicyEvolutionGovernanceEngine()
        result = engine.run({"policy_versions": ["v1", "v2"]})
        assert len(result["policy_hash_chain"]) == 64

    def test_to_schema(self):
        engine = PolicyEvolutionGovernanceEngine()
        result = engine.run({"governance_id": "LPS-PE-x", "version_count": 5})
        schema = engine.to_schema(result)
        assert isinstance(schema, PolicyEvolutionGovernance)
        assert schema.version_count == 5


class TestAdaptivePromptLineageTracker:
    def test_run_defaults(self):
        tracker = AdaptivePromptLineageTracker()
        result = tracker.run()
        assert result["lineage_id"].startswith("LPS-AP-")
        assert len(result["prompt_versions"]) == 3

    def test_run_with_custom_data(self):
        tracker = AdaptivePromptLineageTracker()
        result = tracker.run({"prompt_versions": ["p1", "p2", "p3", "p4"], "lineage_depth": 4})
        assert result["lineage_depth"] == 4
        assert len(result["prompt_versions"]) == 4

    def test_to_schema(self):
        tracker = AdaptivePromptLineageTracker()
        result = tracker.run({"lineage_id": "LPS-AP-x", "lineage_verified": True})
        schema = tracker.to_schema(result)
        assert isinstance(schema, AdaptivePromptLineage)
        assert schema.lineage_verified is True


class TestReplayVerificationEngine:
    def test_run_defaults(self):
        engine = ReplayVerificationEngine()
        result = engine.run()
        assert result["verification_id"].startswith("LPS-RV-")
        assert result["replay_attempts"] == 5

    def test_run_deterministic_when_high_success(self):
        engine = ReplayVerificationEngine()
        result = engine.run({"replay_success_rate": 0.95})
        assert result["deterministic_verified"] is True

    def test_to_schema(self):
        engine = ReplayVerificationEngine()
        result = engine.run({"verification_id": "LPS-RV-x"})
        schema = engine.to_schema(result)
        assert isinstance(schema, ReplayVerification)


class TestRollbackVerificationEngine:
    def test_run_defaults(self):
        engine = RollbackVerificationEngine()
        result = engine.run()
        assert result["verification_id"].startswith("LPS-RB-")
        assert result["rollback_attempts"] == 0
        assert result["rollback_success_rate"] == 1.0
        assert result["rollback_safe"] is True

    def test_to_schema(self):
        engine = RollbackVerificationEngine()
        result = engine.run({"verification_id": "LPS-RB-x", "rollback_success_rate": 0.8})
        schema = engine.to_schema(result)
        assert isinstance(schema, RollbackVerification)
        assert schema.rollback_success_rate == 0.8


class TestTenantIsolationEnforcer:
    def test_run_defaults(self):
        enforcer = TenantIsolationEnforcer()
        result = enforcer.run()
        assert result["enforcement_id"].startswith("LPS-TI-")
        assert result["enforcement_level"] == "STRICT"
        assert result["cross_tenant_leaks"] == 0

    def test_to_schema(self):
        enforcer = TenantIsolationEnforcer()
        result = enforcer.run({"enforcement_id": "LPS-TI-x", "cross_tenant_leaks": 5})
        schema = enforcer.to_schema(result)
        assert isinstance(schema, TenantIsolationEnforcement)
        assert schema.cross_tenant_leaks == 5


class TestBoundedLearningController:
    def test_run_defaults(self):
        controller = BoundedLearningController()
        result = controller.run()
        assert result["control_id"].startswith("LPS-BL-")
        assert result["autonomy_level"] == "SUPERVISED"
        assert result["is_bounded"] is True

    def test_to_schema(self):
        controller = BoundedLearningController()
        result = controller.run({"control_id": "LPS-BL-x", "autonomy_level": "LIMITED"})
        schema = controller.to_schema(result)
        assert isinstance(schema, BoundedLearningControl)
        assert schema.autonomy_level == "LIMITED"


# ---------------------------------------------------------------------------
# Engine tests
# ---------------------------------------------------------------------------

class TestProductionSandboxEngine:
    def test_singleton_same_instance(self):
        ProductionSandboxEngine.reset_instance()
        e1 = ProductionSandboxEngine.get_instance()
        e2 = ProductionSandboxEngine.get_instance()
        assert e1 is e2

    def test_reset_instance(self):
        ProductionSandboxEngine.reset_instance()
        e1 = ProductionSandboxEngine.get_instance()
        ProductionSandboxEngine.reset_instance()
        e2 = ProductionSandboxEngine.get_instance()
        assert e1 is not e2

    def test_thread_safety(self):
        ProductionSandboxEngine.reset_instance()
        instances = []

        def get_instance():
            instances.append(ProductionSandboxEngine.get_instance())

        threads = [threading.Thread(target=get_instance) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        first = instances[0]
        for inst in instances:
            assert inst is first

    def test_assess_empty_data(self):
        ProductionSandboxEngine.reset_instance()
        engine = ProductionSandboxEngine.get_instance()
        report = engine.assess()
        assert report.report_id.startswith("LPS-")
        assert report.learning_approval_workflow is not None
        assert report.policy_evolution_governance is not None
        assert report.adaptive_prompt_lineage is not None
        assert report.replay_verification is not None
        assert report.rollback_verification is not None
        assert report.tenant_isolation_enforcement is not None
        assert report.bounded_learning_control is not None
        assert 0.0 <= report.overall_sandbox_score <= 1.0

    def test_assess_full_data(self):
        ProductionSandboxEngine.reset_instance()
        engine = ProductionSandboxEngine.get_instance()
        data = {
            "learning_approval_workflow": {
                "approval_id": "LPS-LA-full",
                "pending_approvals": 2,
                "approved_count": 8,
            },
            "policy_evolution_governance": {
                "governance_id": "LPS-PE-full",
                "evolution_fitness": 0.88,
                "governance_approved": True,
            },
            "adaptive_prompt_lineage": {
                "lineage_id": "LPS-AP-full",
                "lineage_verified": True,
            },
            "replay_verification": {
                "verification_id": "LPS-RV-full",
                "replay_success_rate": 0.99,
            },
            "rollback_verification": {
                "verification_id": "LPS-RB-full",
                "rollback_success_rate": 0.95,
            },
            "tenant_isolation_enforcement": {
                "enforcement_id": "LPS-TI-full",
            },
            "bounded_learning_control": {
                "control_id": "LPS-BL-full",
            },
        }
        report = engine.assess(data)
        assert report.learning_approval_workflow.approval_id == "LPS-LA-full"
        assert report.policy_evolution_governance.evolution_fitness == 0.88
        assert report.adaptive_prompt_lineage.lineage_verified is True

    def test_report_id_format(self):
        ProductionSandboxEngine.reset_instance()
        engine = ProductionSandboxEngine.get_instance()
        report = engine.assess()
        parts = report.report_id.split("-")
        assert parts[0] == "LPS"
        # Format: LPS-YYYYMMDD-HHMMSS-8hex
        assert len(parts[1]) == 8  # date
        assert len(parts[2]) == 6  # time
        assert len(parts[3]) == 8  # hex

    def test_deterministic_same_input(self):
        ProductionSandboxEngine.reset_instance()
        engine = ProductionSandboxEngine.get_instance()
        data = {"learning_approval_workflow": {"approval_id": "LPS-LA-det", "approved_count": 10}}
        r1 = engine.assess(data)
        r2 = engine.assess(data)
        assert r1.learning_approval_workflow.approval_rate == r2.learning_approval_workflow.approval_rate
        assert r1.overall_sandbox_score == r2.overall_sandbox_score

    def test_prefix_value(self):
        assert PREFIX == "LPS"


# ---------------------------------------------------------------------------
# Reporter tests
# ---------------------------------------------------------------------------

class TestProductionSandboxReporter:
    def _make_report(self):
        from datetime import datetime
        return ProductionSandboxReport(
            report_id="LPS-20260101-120000-abcdef01",
            generated_at=datetime(2026, 1, 1, 12, 0, 0),
            learning_approval_workflow=LearningApprovalWorkflow(
                approval_id="LPS-LA-rpt",
                pending_approvals=1,
                approved_count=4,
                approval_rate=0.8,
                approval_states=["pending", "approved"],
                approval_hash="ahash",
            ),
            policy_evolution_governance=PolicyEvolutionGovernance(
                governance_id="LPS-PE-rpt",
                policy_versions=["v1", "v2"],
                evolution_fitness=0.7,
                governance_approved=True,
                version_count=2,
            ),
            adaptive_prompt_lineage=AdaptivePromptLineage(
                lineage_id="LPS-AP-rpt",
                lineage_depth=2,
                lineage_verified=True,
            ),
            replay_verification=ReplayVerification(
                verification_id="LPS-RV-rpt",
                replay_attempts=3,
                replay_success_rate=0.9,
                deterministic_verified=True,
            ),
            rollback_verification=RollbackVerification(
                verification_id="LPS-RB-rpt",
                rollback_attempts=1,
                rollback_success_rate=0.85,
                rollback_safe=True,
            ),
            tenant_isolation_enforcement=TenantIsolationEnforcement(
                enforcement_id="LPS-TI-rpt",
                tenant_ids=["t1", "t2"],
                isolation_verified=True,
                cross_tenant_leaks=0,
                enforcement_level="STRICT",
            ),
            bounded_learning_control=BoundedLearningControl(
                control_id="LPS-BL-rpt",
                autonomy_level="SUPERVISED",
                bound_violations=0,
                is_bounded=True,
            ),
            overall_sandbox_score=0.85,
            summary="All checks passed",
        )

    def test_export_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ProductionSandboxReporter(output_dir=tmpdir)
            filepath = reporter.export_json(report)
            assert os.path.exists(filepath)
            assert filepath.endswith(".json")
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "LPS-20260101-120000-abcdef01"

    def test_export_markdown(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ProductionSandboxReporter(output_dir=tmpdir)
            filepath = reporter.export_markdown(report)
            assert os.path.exists(filepath)
            assert filepath.endswith(".md")
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            assert "ProductionSandbox Simulation Report" in content
            assert report.report_id in content

    def test_export_html(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ProductionSandboxReporter(output_dir=tmpdir)
            filepath = reporter.export_html(report)
            assert os.path.exists(filepath)
            assert filepath.endswith(".html")
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            assert "ProductionSandbox Simulation Report" in content
            assert "<table>" in content

    def test_reporter_no_output_dir(self):
        report = self._make_report()
        reporter = ProductionSandboxReporter()
        filepath = reporter.export_json(report)
        try:
            assert os.path.exists(filepath)
            assert filepath.endswith(".json")
        finally:
            if os.path.exists(filepath):
                os.unlink(filepath)

    def test_model_dump_used(self):
        """Verify model_dump(mode='json') is used (not model_dump_json)."""
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ProductionSandboxReporter(output_dir=tmpdir)
            filepath = reporter.export_json(report)
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            # Datetime should be serialized as ISO string
            assert isinstance(data["generated_at"], str)


# ---------------------------------------------------------------------------
# Cross-cutting / integration tests
# ---------------------------------------------------------------------------

class TestLearningBoundedAndReplayable:
    def test_bounded_controller_is_bounded(self):
        controller = BoundedLearningController()
        result = controller.run({"is_bounded": True, "bound_violations": 0})
        assert result["is_bounded"] is True
        schema = controller.to_schema(result)
        assert schema.is_bounded is True
        assert schema.bound_violations == 0

    def test_replay_verifier_high_success_is_deterministic(self):
        engine = ReplayVerificationEngine()
        result = engine.run({"replay_success_rate": 1.0})
        assert result["deterministic_verified"] is True
        assert result["replay_success_rate"] == 1.0


class TestRollbackVerification:
    def test_rollback_safe_by_default(self):
        engine = RollbackVerificationEngine()
        result = engine.run()
        assert result["rollback_safe"] is True

    def test_rollback_unsafe_when_specified(self):
        engine = RollbackVerificationEngine()
        result = engine.run({"rollback_safe": False})
        assert result["rollback_safe"] is False


class TestTenantIsolationEnforcement:
    def test_no_leaks_by_default(self):
        enforcer = TenantIsolationEnforcer()
        result = enforcer.run()
        assert result["cross_tenant_leaks"] == 0
        assert result["isolation_verified"] is True

    def test_leaks_detected(self):
        enforcer = TenantIsolationEnforcer()
        result = enforcer.run({"cross_tenant_leaks": 3, "isolation_verified": False})
        assert result["cross_tenant_leaks"] == 3
        assert result["isolation_verified"] is False


class TestPromptLineageVerification:
    def test_lineage_not_verified_by_default(self):
        tracker = AdaptivePromptLineageTracker()
        result = tracker.run()
        assert result["lineage_verified"] is False

    def test_lineage_verified_when_set(self):
        tracker = AdaptivePromptLineageTracker()
        result = tracker.run({"lineage_verified": True})
        assert result["lineage_verified"] is True
        assert len(result["lineage_hash"]) == 64


class TestPolicyEvolutionGovernance:
    def test_not_approved_by_default(self):
        engine = PolicyEvolutionGovernanceEngine()
        result = engine.run()
        assert result["governance_approved"] is False

    def test_approved_when_set(self):
        engine = PolicyEvolutionGovernanceEngine()
        result = engine.run({"governance_approved": True})
        assert result["governance_approved"] is True


class TestApprovalWorkflow:
    def test_approval_hash_computed(self):
        engine = LearningApprovalWorkflowEngine()
        result = engine.run({"approval_states": ["pending", "approved"]})
        assert len(result["approval_hash"]) == 64

    def test_empty_states_yields_hash(self):
        engine = LearningApprovalWorkflowEngine()
        result = engine.run({"approval_states": []})
        assert len(result["approval_hash"]) == 64


class TestPrefixConvention:
    def test_all_schema_ids_start_with_lps(self):
        """Verify all schema ID fields start with LPS prefix."""
        assert LearningApprovalWorkflow(approval_id="LPS-test").approval_id.startswith("LPS-")
        assert PolicyEvolutionGovernance(governance_id="LPS-test").governance_id.startswith("LPS-")
        assert AdaptivePromptLineage(lineage_id="LPS-test").lineage_id.startswith("LPS-")
        assert ReplayVerification(verification_id="LPS-test").verification_id.startswith("LPS-")
        assert RollbackVerification(verification_id="LPS-test").verification_id.startswith("LPS-")
        assert TenantIsolationEnforcement(enforcement_id="LPS-test").enforcement_id.startswith("LPS-")
        assert BoundedLearningControl(control_id="LPS-test").control_id.startswith("LPS-")

    def test_hashing_uses_sha256(self):
        """Verify all components use sha256 (64-char hex output)."""
        result = LearningApprovalWorkflowEngine().run({"approval_states": ["x"]})
        assert len(result["approval_hash"]) == 64

        result = PolicyEvolutionGovernanceEngine().run({"policy_versions": ["x"]})
        assert len(result["policy_hash_chain"]) == 64

        result = AdaptivePromptLineageTracker().run({"prompt_versions": ["x"]})
        assert len(result["lineage_hash"]) == 64

        result = ReplayVerificationEngine().run({"replay_steps": ["x"]})
        assert len(result["replay_hash_chain"]) == 64

        result = RollbackVerificationEngine().run({"rollback_states": ["x"]})
        assert len(result["rollback_hash"]) == 64

        result = TenantIsolationEnforcer().run({"tenant_ids": ["x"]})
        assert len(result["isolation_hash"]) == 64

        result = BoundedLearningController().run({"learning_bounds": ["x"]})
        assert len(result["control_hash"]) == 64


class TestListIsolation:
    def test_component_lists_are_independent(self):
        """Verify that list fields are isolated between instances."""
        obj1 = LearningApprovalWorkflow(
            approval_id="LPS-LA-1",
            approval_states=["a", "b"],
        )
        obj2 = LearningApprovalWorkflow(
            approval_id="LPS-LA-2",
            approval_states=["c", "d"],
        )
        assert obj1.approval_states != obj2.approval_states
        obj1.approval_states.append("x")
        assert "x" not in obj2.approval_states
