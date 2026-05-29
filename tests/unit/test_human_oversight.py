"""tests/unit/test_human_oversight.py — tests for human oversight governance"""

from __future__ import annotations

import json
import os
import tempfile
import threading
from datetime import datetime

import pytest

from governance.human_oversight.schemas import (
    HumanApprovalWorkflow,
    OperatorInterventionControl,
    GovernanceEscalationRouting,
    ExplainabilitySnapshot,
    ExecutiveOverrideMechanism,
    DecisionAuditTrail,
    EnterpriseGovernanceHumanInLoopGate,
    HumanOversightReport,
)
from governance.human_oversight.approval_workflow import HumanApprovalWorkflowEngine
from governance.human_oversight.intervention_control import OperatorInterventionController
from governance.human_oversight.escalation_router import GovernanceEscalationRouter
from governance.human_oversight.explainability_snapshotter import ExplainabilitySnapshotter
from governance.human_oversight.executive_override import ExecutiveOverrideController
from governance.human_oversight.audit_trail import DecisionAuditTrailEngine
from governance.human_oversight.human_in_loop_gate import EnterpriseGovernanceHumanInLoopGateEngine
from governance.human_oversight.engine import HumanOversightEngine
from governance.human_oversight.reporter import HumanOversightReporter


# ---------------------------------------------------------------------------
# 1. HumanApprovalWorkflow schema
# ---------------------------------------------------------------------------

class TestHumanApprovalWorkflowSchema:
    def test_defaults(self):
        obj = HumanApprovalWorkflow(workflow_id="GHO-HA-default")
        assert obj.workflow_id == "GHO-HA-default"
        assert obj.__version__ == "1.0.0"
        assert obj.pending_approvals == 0
        assert obj.approval_rate == 0.0
        assert obj.avg_approval_latency_ms == 0.0
        assert obj.workflow_states == []

    def test_custom_values(self):
        obj = HumanApprovalWorkflow(
            workflow_id="GHO-HA-custom",
            pending_approvals=5,
            approval_rate=0.8,
            avg_approval_latency_ms=150.0,
            workflow_states=["pending", "approved"],
        )
        assert obj.pending_approvals == 5
        assert obj.approval_rate == 0.8
        assert obj.avg_approval_latency_ms == 150.0
        assert obj.workflow_states == ["pending", "approved"]

    def test_approval_rate_bounds(self):
        with pytest.raises(Exception):
            HumanApprovalWorkflow(workflow_id="x", approval_rate=1.5)
        with pytest.raises(Exception):
            HumanApprovalWorkflow(workflow_id="x", approval_rate=-0.1)

    def test_pending_approvals_ge_zero(self):
        with pytest.raises(Exception):
            HumanApprovalWorkflow(workflow_id="x", pending_approvals=-1)


# ---------------------------------------------------------------------------
# 2. OperatorInterventionControl schema
# ---------------------------------------------------------------------------

class TestOperatorInterventionControlSchema:
    def test_defaults(self):
        obj = OperatorInterventionControl(intervention_id="GHO-OI-default")
        assert obj.__version__ == "1.0.0"
        assert obj.interventions_triggered == 0
        assert obj.intervention_acceptance_rate == 0.0
        assert obj.override_decisions == []
        assert obj.intervention_lineage_hash == ""

    def test_custom_values(self):
        obj = OperatorInterventionControl(
            intervention_id="GHO-OI-custom",
            interventions_triggered=5,
            intervention_acceptance_rate=0.75,
            override_decisions=["granted"],
            intervention_lineage_hash="abc123",
        )
        assert obj.interventions_triggered == 5
        assert obj.intervention_acceptance_rate == 0.75
        assert obj.override_decisions == ["granted"]
        assert obj.intervention_lineage_hash == "abc123"


# ---------------------------------------------------------------------------
# 3. GovernanceEscalationRouting schema
# ---------------------------------------------------------------------------

class TestGovernanceEscalationRoutingSchema:
    def test_defaults(self):
        obj = GovernanceEscalationRouting(escalation_id="GHO-GE-default")
        assert obj.escalation_levels == []
        assert obj.escalation_count == 0
        assert obj.routing_accuracy == 0.0
        assert obj.escalation_hash == ""

    def test_custom_values(self):
        obj = GovernanceEscalationRouting(
            escalation_id="GHO-GE-custom",
            escalation_levels=["L1", "L2"],
            escalation_count=3,
            routing_accuracy=0.9,
            escalation_hash="hash123",
        )
        assert obj.escalation_levels == ["L1", "L2"]
        assert obj.escalation_count == 3
        assert obj.routing_accuracy == 0.9


# ---------------------------------------------------------------------------
# 4. ExplainabilitySnapshot schema
# ---------------------------------------------------------------------------

class TestExplainabilitySnapshotSchema:
    def test_defaults(self):
        obj = ExplainabilitySnapshot(snapshot_id="GHO-ES-default")
        assert obj.explanation_depth == 0
        assert obj.explainability_score == 0.0
        assert obj.decision_factors == []
        assert obj.snapshot_hash == ""
        assert isinstance(obj.snapshot_timestamp, datetime)

    def test_custom_values(self):
        ts = datetime.utcnow()
        obj = ExplainabilitySnapshot(
            snapshot_id="GHO-ES-custom",
            explanation_depth=4,
            explainability_score=0.85,
            decision_factors=["f1", "f2"],
            snapshot_hash="es_hash",
            snapshot_timestamp=ts,
        )
        assert obj.explanation_depth == 4
        assert obj.explainability_score == 0.85
        assert obj.decision_factors == ["f1", "f2"]
        assert obj.snapshot_timestamp == ts


# ---------------------------------------------------------------------------
# 5. ExecutiveOverrideMechanism schema
# ---------------------------------------------------------------------------

class TestExecutiveOverrideMechanismSchema:
    def test_defaults(self):
        obj = ExecutiveOverrideMechanism(override_id="GHO-EO-default")
        assert obj.overrides_available == 0
        assert obj.overrides_executed == 0
        assert obj.override_audit_hash == ""
        assert obj.emergency_overrides == []
        assert obj.executive_approval_required is True

    def test_custom_values(self):
        obj = ExecutiveOverrideMechanism(
            override_id="GHO-EO-custom",
            overrides_available=5,
            overrides_executed=2,
            override_audit_hash="audit_hash",
            emergency_overrides=["e1"],
            executive_approval_required=False,
        )
        assert obj.overrides_available == 5
        assert obj.overrides_executed == 2
        assert obj.executive_approval_required is False


# ---------------------------------------------------------------------------
# 6. DecisionAuditTrail schema
# ---------------------------------------------------------------------------

class TestDecisionAuditTrailSchema:
    def test_defaults(self):
        obj = DecisionAuditTrail(trail_id="GHO-DA-default")
        assert obj.audit_entries == 0
        assert obj.audit_completeness == 0.0
        assert obj.trail_hash_chain == ""
        assert obj.auditor_verifications == 0
        assert obj.immutable_trail is True

    def test_custom_values(self):
        obj = DecisionAuditTrail(
            trail_id="GHO-DA-custom",
            audit_entries=50,
            audit_completeness=0.99,
            trail_hash_chain="chain_hash",
            auditor_verifications=4,
            immutable_trail=False,
        )
        assert obj.audit_entries == 50
        assert obj.audit_completeness == 0.99
        assert obj.immutable_trail is False


# ---------------------------------------------------------------------------
# 7. EnterpriseGovernanceHumanInLoopGate schema
# ---------------------------------------------------------------------------

class TestEnterpriseGovernanceHumanInLoopGateSchema:
    def test_defaults(self):
        obj = EnterpriseGovernanceHumanInLoopGate(gate_id="GHO-SH-default")
        assert obj.gate_checks_passed == 0
        assert obj.gate_checks_failed == 0
        assert obj.human_override_required is True
        assert obj.gate_decisions == []
        assert obj.enterprise_governance_hash == ""

    def test_custom_values(self):
        obj = EnterpriseGovernanceHumanInLoopGate(
            gate_id="GHO-SH-custom",
            gate_checks_passed=8,
            gate_checks_failed=2,
            human_override_required=False,
            gate_decisions=["approved"],
            enterprise_governance_hash="sov_hash",
        )
        assert obj.gate_checks_passed == 8
        assert obj.gate_checks_failed == 2
        assert obj.human_override_required is False


# ---------------------------------------------------------------------------
# 8. HumanOversightReport schema
# ---------------------------------------------------------------------------

class TestHumanOversightReportSchema:
    def test_defaults(self):
        report = HumanOversightReport(report_id="GHO-test")
        assert report.__version__ == "1.0.0"
        assert report.human_approval_workflow is None
        assert report.operator_intervention_control is None
        assert report.governance_escalation_routing is None
        assert report.explainability_snapshot is None
        assert report.executive_override_mechanism is None
        assert report.decision_audit_trail is None
        assert report.enterprise_governance_human_in_loop_gate is None
        assert report.overall_oversight_score == 0.0
        assert report.summary == ""

    def test_with_all_components(self):
        haw = HumanApprovalWorkflow(workflow_id="GHO-HA-full", approval_rate=0.9)
        oic = OperatorInterventionControl(intervention_id="GHO-OI-full", intervention_acceptance_rate=0.8)
        ger = GovernanceEscalationRouting(escalation_id="GHO-GE-full", routing_accuracy=0.85)
        es_snap = ExplainabilitySnapshot(snapshot_id="GHO-ES-full", explainability_score=0.75)
        eom = ExecutiveOverrideMechanism(override_id="GHO-EO-full")
        dat = DecisionAuditTrail(trail_id="GHO-DA-full", audit_completeness=0.95)
        shg = EnterpriseGovernanceHumanInLoopGate(gate_id="GHO-SH-full")

        report = HumanOversightReport(
            report_id="GHO-full",
            human_approval_workflow=haw,
            operator_intervention_control=oic,
            governance_escalation_routing=ger,
            explainability_snapshot=es_snap,
            executive_override_mechanism=eom,
            decision_audit_trail=dat,
            enterprise_governance_human_in_loop_gate=shg,
            overall_oversight_score=0.85,
            summary="All good",
        )
        assert report.human_approval_workflow.approval_rate == 0.9
        assert report.operator_intervention_control.intervention_acceptance_rate == 0.8
        assert report.overall_oversight_score == 0.85


# ---------------------------------------------------------------------------
# Components: Approval Workflow Engine
# ---------------------------------------------------------------------------

class TestHumanApprovalWorkflowEngine:
    def test_run_defaults(self):
        engine = HumanApprovalWorkflowEngine()
        result = engine.run()
        assert result["workflow_id"].startswith("GHO-HA-")
        assert result["pending_approvals"] >= 0
        assert 0.0 <= result["approval_rate"] <= 1.0

    def test_run_custom_data(self):
        engine = HumanApprovalWorkflowEngine()
        result = engine.run({"pending_approvals": 0, "approved": 5, "avg_latency_ms": 100.0})
        assert result["approval_rate"] == 1.0
        assert result["avg_approval_latency_ms"] == 100.0

    def test_to_schema(self):
        engine = HumanApprovalWorkflowEngine()
        result = engine.run()
        schema = engine.to_schema(result)
        assert isinstance(schema, HumanApprovalWorkflow)
        assert schema.workflow_id == result["workflow_id"]


# ---------------------------------------------------------------------------
# Components: Operator Intervention Controller
# ---------------------------------------------------------------------------

class TestOperatorInterventionController:
    def test_run_defaults(self):
        controller = OperatorInterventionController()
        result = controller.run()
        assert result["intervention_id"].startswith("GHO-OI-")
        assert len(result["intervention_lineage_hash"]) == 64

    def test_run_custom_data(self):
        controller = OperatorInterventionController()
        result = controller.run({"interventions_triggered": 10, "interventions_accepted": 8})
        assert result["interventions_triggered"] == 10
        assert result["intervention_acceptance_rate"] == 0.8

    def test_to_schema(self):
        controller = OperatorInterventionController()
        result = controller.run()
        schema = controller.to_schema(result)
        assert isinstance(schema, OperatorInterventionControl)


# ---------------------------------------------------------------------------
# Components: Governance Escalation Router
# ---------------------------------------------------------------------------

class TestGovernanceEscalationRouter:
    def test_run_defaults(self):
        router = GovernanceEscalationRouter()
        result = router.run()
        assert result["escalation_id"].startswith("GHO-GE-")
        assert len(result["escalation_hash"]) == 64
        assert "L1" in result["escalation_levels"]

    def test_run_custom_data(self):
        router = GovernanceEscalationRouter()
        result = router.run({"escalation_count": 12, "routing_accuracy": 0.95})
        assert result["escalation_count"] == 12
        assert result["routing_accuracy"] == 0.95

    def test_to_schema(self):
        router = GovernanceEscalationRouter()
        result = router.run()
        schema = router.to_schema(result)
        assert isinstance(schema, GovernanceEscalationRouting)


# ---------------------------------------------------------------------------
# Components: Explainability Snapshotter
# ---------------------------------------------------------------------------

class TestExplainabilitySnapshotter:
    def test_run_defaults(self):
        snapshotter = ExplainabilitySnapshotter()
        result = snapshotter.run()
        assert result["snapshot_id"].startswith("GHO-ES-")
        assert len(result["snapshot_hash"]) == 64
        assert isinstance(result["snapshot_timestamp"], datetime)

    def test_run_custom_data(self):
        snapshotter = ExplainabilitySnapshotter()
        result = snapshotter.run({"explanation_depth": 5, "explainability_score": 0.9})
        assert result["explanation_depth"] == 5
        assert result["explainability_score"] == 0.9

    def test_to_schema(self):
        snapshotter = ExplainabilitySnapshotter()
        result = snapshotter.run()
        schema = snapshotter.to_schema(result)
        assert isinstance(schema, ExplainabilitySnapshot)


# ---------------------------------------------------------------------------
# Components: Executive Override Controller
# ---------------------------------------------------------------------------

class TestExecutiveOverrideController:
    def test_run_defaults(self):
        controller = ExecutiveOverrideController()
        result = controller.run()
        assert result["override_id"].startswith("GHO-EO-")
        assert len(result["override_audit_hash"]) == 64
        assert result["executive_approval_required"] is True

    def test_run_custom_data(self):
        controller = ExecutiveOverrideController()
        result = controller.run({
            "overrides_available": 20,
            "overrides_executed": 5,
            "executive_approval_required": False,
        })
        assert result["overrides_available"] == 20
        assert result["overrides_executed"] == 5
        assert result["executive_approval_required"] is False

    def test_to_schema(self):
        controller = ExecutiveOverrideController()
        result = controller.run()
        schema = controller.to_schema(result)
        assert isinstance(schema, ExecutiveOverrideMechanism)


# ---------------------------------------------------------------------------
# Components: Decision Audit Trail Engine
# ---------------------------------------------------------------------------

class TestDecisionAuditTrailEngine:
    def test_run_defaults(self):
        engine = DecisionAuditTrailEngine()
        result = engine.run()
        assert result["trail_id"].startswith("GHO-DA-")
        assert len(result["trail_hash_chain"]) == 64
        assert result["immutable_trail"] is True

    def test_run_custom_data(self):
        engine = DecisionAuditTrailEngine()
        result = engine.run({"audit_entries": 100, "audit_completeness": 0.99, "auditor_verifications": 5})
        assert result["audit_entries"] == 100
        assert result["audit_completeness"] == 0.99
        assert result["auditor_verifications"] == 5

    def test_to_schema(self):
        engine = DecisionAuditTrailEngine()
        result = engine.run()
        schema = engine.to_schema(result)
        assert isinstance(schema, DecisionAuditTrail)


# ---------------------------------------------------------------------------
# Components: Enterprise Governance Human-In-Loop Gate Engine
# ---------------------------------------------------------------------------

class TestEnterpriseGovernanceHumanInLoopGateEngine:
    def test_run_defaults(self):
        engine = EnterpriseGovernanceHumanInLoopGateEngine()
        result = engine.run()
        assert result["gate_id"].startswith("GHO-SH-")
        assert len(result["enterprise_governance_hash"]) == 64
        assert result["human_override_required"] is True

    def test_run_custom_data(self):
        engine = EnterpriseGovernanceHumanInLoopGateEngine()
        result = engine.run({
            "gate_checks_passed": 10,
            "gate_checks_failed": 0,
            "human_override_required": False,
        })
        assert result["gate_checks_passed"] == 10
        assert result["gate_checks_failed"] == 0
        assert result["human_override_required"] is False

    def test_to_schema(self):
        engine = EnterpriseGovernanceHumanInLoopGateEngine()
        result = engine.run()
        schema = engine.to_schema(result)
        assert isinstance(schema, EnterpriseGovernanceHumanInLoopGate)


# ---------------------------------------------------------------------------
# Engine singleton and assessment
# ---------------------------------------------------------------------------

class TestHumanOversightEngine:
    def teardown_method(self):
        HumanOversightEngine.reset_instance()

    def test_singleton(self):
        e1 = HumanOversightEngine.get_instance()
        e2 = HumanOversightEngine.get_instance()
        assert e1 is e2

    def test_singleton_reset(self):
        e1 = HumanOversightEngine.get_instance()
        HumanOversightEngine.reset_instance()
        e2 = HumanOversightEngine.get_instance()
        assert e1 is not e2

    def test_thread_safety(self):
        instances = []

        def get_instance():
            instances.append(HumanOversightEngine.get_instance())

        HumanOversightEngine.reset_instance()
        threads = [threading.Thread(target=get_instance) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        first = instances[0]
        for inst in instances:
            assert inst is first

    def test_assess_empty_data(self):
        engine = HumanOversightEngine()
        report = engine.assess()
        assert isinstance(report, HumanOversightReport)
        assert report.report_id.startswith("GHO-")
        assert report.human_approval_workflow is not None
        assert report.operator_intervention_control is not None
        assert report.governance_escalation_routing is not None
        assert report.explainability_snapshot is not None
        assert report.executive_override_mechanism is not None
        assert report.decision_audit_trail is not None
        assert report.enterprise_governance_human_in_loop_gate is not None
        assert 0.0 <= report.overall_oversight_score <= 1.0

    def test_assess_full_data(self):
        engine = HumanOversightEngine()
        data = {
            "approval": {"pending_approvals": 2, "approved": 8},
            "intervention": {"interventions_triggered": 10, "interventions_accepted": 10},
            "escalation": {"routing_accuracy": 1.0},
            "explainability": {"explainability_score": 1.0},
            "audit": {"audit_completeness": 1.0},
            "gate": {"gate_checks_passed": 10, "gate_checks_failed": 0},
        }
        report = engine.assess(data)
        assert report.overall_oversight_score > 0.9

    def test_report_id_format(self):
        engine = HumanOversightEngine()
        report = engine.assess()
        parts = report.report_id.split("-")
        assert len(parts) >= 4
        assert parts[0] == "GHO"

    def test_determinism(self):
        engine = HumanOversightEngine()
        data = {"approval": {"approved": 10}}
        report1 = engine.assess(data)
        report2 = engine.assess(data)
        # Same input should produce same scores (though report IDs differ)
        assert report1.overall_oversight_score == report2.overall_oversight_score
        assert report1.report_id != report2.report_id


# ---------------------------------------------------------------------------
# Reporter: JSON, Markdown, HTML
# ---------------------------------------------------------------------------

class TestHumanOversightReporter:
    def _make_report(self) -> HumanOversightReport:
        haw = HumanApprovalWorkflow(workflow_id="GHO-HA-rpt", approval_rate=0.9)
        oic = OperatorInterventionControl(intervention_id="GHO-OI-rpt", intervention_acceptance_rate=0.85)
        ger = GovernanceEscalationRouting(escalation_id="GHO-GE-rpt", routing_accuracy=0.88)
        es_snap = ExplainabilitySnapshot(snapshot_id="GHO-ES-rpt", explainability_score=0.8)
        eom = ExecutiveOverrideMechanism(override_id="GHO-EO-rpt", overrides_available=10, overrides_executed=3)
        dat = DecisionAuditTrail(trail_id="GHO-DA-rpt", audit_completeness=0.97)
        shg = EnterpriseGovernanceHumanInLoopGate(gate_id="GHO-SH-rpt", gate_checks_passed=8, gate_checks_failed=2)

        return HumanOversightReport(
            report_id="GHO-RPT-TEST",
            human_approval_workflow=haw,
            operator_intervention_control=oic,
            governance_escalation_routing=ger,
            explainability_snapshot=es_snap,
            executive_override_mechanism=eom,
            decision_audit_trail=dat,
            enterprise_governance_human_in_loop_gate=shg,
            overall_oversight_score=0.87,
            summary="Test summary",
        )

    def test_export_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = HumanOversightReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "GHO-RPT-TEST"
            assert data["overall_oversight_score"] == 0.87

    def test_export_markdown(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = HumanOversightReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "HumanOversight Simulation Report" in content
            assert "GHO-RPT-TEST" in content
            assert "Test summary" in content
            assert "Human Approval Workflow" in content
            assert "Operator Intervention Control" in content
            assert "Governance Escalation Routing" in content
            assert "Explainability Snapshot" in content
            assert "Executive Override Mechanism" in content
            assert "Decision Audit Trail" in content
            assert "Enterprise Governance Human-In-Loop Gate" in content

    def test_export_html(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = HumanOversightReporter(output_dir=tmpdir)
            path = reporter.export_html(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "<!DOCTYPE html>" in content
            assert "HumanOversight Simulation Report" in content
            assert "GHO-RPT-TEST" in content
            assert "_add_replay_table" in content or "<table>" in content


# ---------------------------------------------------------------------------
# Human oversight domain tests
# ---------------------------------------------------------------------------

class TestHumanOversightDomain:
    def test_approval_workflow_requires_approval(self):
        engine = HumanApprovalWorkflowEngine()
        result = engine.run({"pending_approvals": 5, "approved": 0})
        assert result["pending_approvals"] == 5
        assert result["approval_rate"] == 0.0

    def test_escalation_routing_accuracy(self):
        router = GovernanceEscalationRouter()
        result = router.run({"routing_accuracy": 0.75})
        schema = router.to_schema(result)
        assert 0.0 <= schema.routing_accuracy <= 1.0

    def test_explainability_snapshot_content(self):
        snapshotter = ExplainabilitySnapshotter()
        result = snapshotter.run({"decision_factors": ["accuracy", "fairness", "bias_check"]})
        schema = snapshotter.to_schema(result)
        assert "accuracy" in schema.decision_factors
        assert "fairness" in schema.decision_factors
        assert "bias_check" in schema.decision_factors


# ---------------------------------------------------------------------------
# Override domain tests
# ---------------------------------------------------------------------------

class TestOverrideMechanisms:
    def test_executive_override_mechanism(self):
        controller = ExecutiveOverrideController()
        result = controller.run()
        schema = controller.to_schema(result)
        assert schema.executive_approval_required is True
        assert schema.overrides_available >= 0
        assert schema.overrides_executed >= 0

    def test_emergency_override_trail(self):
        controller = ExecutiveOverrideController()
        result = controller.run({"emergency_overrides": ["critical_stop", "safety_halt"]})
        schema = controller.to_schema(result)
        assert "critical_stop" in schema.emergency_overrides
        assert "safety_halt" in schema.emergency_overrides
        assert len(schema.override_audit_hash) == 64

    def test_enterprise_governance_gate_human_override_required(self):
        engine = EnterpriseGovernanceHumanInLoopGateEngine()
        result = engine.run()
        assert result["human_override_required"] is True
        schema = engine.to_schema(result)
        assert schema.human_override_required is True


# ---------------------------------------------------------------------------
# Audit domain tests
# ---------------------------------------------------------------------------

class TestAuditTrailDomain:
    def test_decision_audit_trail_immutable(self):
        engine = DecisionAuditTrailEngine()
        result = engine.run()
        assert result["immutable_trail"] is True
        schema = engine.to_schema(result)
        assert schema.immutable_trail is True

    def test_trail_hash_chain_integrity(self):
        engine = DecisionAuditTrailEngine()
        result1 = engine.run({"audit_entries": 50})
        result2 = engine.run({"audit_entries": 50})
        hash1 = result1["trail_hash_chain"]
        hash2 = result2["trail_hash_chain"]
        assert len(hash1) == 64
        # Same data but different timestamps should produce different hashes
        # With same audit_entries but different timestamps, hashes should differ
        assert hash1 != hash2


# ---------------------------------------------------------------------------
# Governance domain tests
# ---------------------------------------------------------------------------

class TestGovernanceDomain:
    def test_human_in_loop_gates_block_autonomous(self):
        engine = EnterpriseGovernanceHumanInLoopGateEngine()
        result = engine.run({"human_override_required": True})
        schema = engine.to_schema(result)
        assert schema.human_override_required is True

    def test_override_mechanisms_are_auditable(self):
        controller = ExecutiveOverrideController()
        result = controller.run()
        schema = controller.to_schema(result)
        assert len(schema.override_audit_hash) == 64

    def test_override_rollback_preserves_state(self):
        controller = ExecutiveOverrideController()
        result1 = controller.run({"overrides_executed": 0})
        schema1 = controller.to_schema(result1)
        assert schema1.overrides_executed == 0

        # Simulate rollback: re-run with same params
        result2 = controller.run({"overrides_executed": 0})
        schema2 = controller.to_schema(result2)
        assert schema2.overrides_executed == 0


# ---------------------------------------------------------------------------
# Prefix and isolation tests
# ---------------------------------------------------------------------------

class TestPrefixAndIsolation:
    def test_prefix_consistency(self):
        engine = HumanApprovalWorkflowEngine()
        result = engine.run()
        assert result["workflow_id"].startswith("GHO-")

    def test_list_isolation(self):
        engine1 = HumanApprovalWorkflowEngine()
        result1 = engine1.run({"workflow_states": ["a"]})
        schema1 = engine1.to_schema(result1)

        result2 = engine1.run({"workflow_states": ["b"]})
        schema2 = engine1.to_schema(result2)

        # Different runs produce independent lists
        assert schema1.workflow_states == ["a"]
        assert schema2.workflow_states == ["b"]
        # Original result dicts are independent
        assert result1["workflow_states"] == ["a"]
