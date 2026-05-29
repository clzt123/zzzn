"""governance/human_oversight/engine — singleton human oversight engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

from governance.human_oversight.schemas import HumanOversightReport
from governance.human_oversight.approval_workflow import HumanApprovalWorkflowEngine
from governance.human_oversight.intervention_control import OperatorInterventionController
from governance.human_oversight.escalation_router import GovernanceEscalationRouter
from governance.human_oversight.explainability_snapshotter import ExplainabilitySnapshotter
from governance.human_oversight.executive_override import ExecutiveOverrideController
from governance.human_oversight.audit_trail import DecisionAuditTrailEngine
from governance.human_oversight.human_in_loop_gate import EnterpriseGovernanceHumanInLoopGateEngine

PREFIX = "GHO"


class HumanOversightEngine:
    """Singleton engine that orchestrates all human oversight components."""

    _instance: HumanOversightEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.approval_engine = HumanApprovalWorkflowEngine()
        self.intervention_controller = OperatorInterventionController()
        self.escalation_router = GovernanceEscalationRouter()
        self.snapshotter = ExplainabilitySnapshotter()
        self.override_controller = ExecutiveOverrideController()
        self.audit_engine = DecisionAuditTrailEngine()
        self.gate_engine = EnterpriseGovernanceHumanInLoopGateEngine()

    @classmethod
    def get_instance(cls) -> HumanOversightEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict | None = None) -> HumanOversightReport:
        data = data or {}

        approval_result = self.approval_engine.run(data.get("approval", {}))
        intervention_result = self.intervention_controller.run(data.get("intervention", {}))
        escalation_result = self.escalation_router.run(data.get("escalation", {}))
        snapshot_result = self.snapshotter.run(data.get("explainability", {}))
        override_result = self.override_controller.run(data.get("override", {}))
        audit_result = self.audit_engine.run(data.get("audit", {}))
        gate_result = self.gate_engine.run(data.get("gate", {}))

        approval_schema = self.approval_engine.to_schema(approval_result)
        intervention_schema = self.intervention_controller.to_schema(intervention_result)
        escalation_schema = self.escalation_router.to_schema(escalation_result)
        snapshot_schema = self.snapshotter.to_schema(snapshot_result)
        override_schema = self.override_controller.to_schema(override_result)
        audit_schema = self.audit_engine.to_schema(audit_result)
        gate_schema = self.gate_engine.to_schema(gate_result)

        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        overall_score = self._compute_overall_score(
            approval_schema.approval_rate,
            intervention_schema.intervention_acceptance_rate,
            escalation_schema.routing_accuracy,
            snapshot_schema.explainability_score,
            override_schema,
            audit_schema.audit_completeness,
            gate_schema,
        )

        return HumanOversightReport(
            report_id=report_id,
            human_approval_workflow=approval_schema,
            operator_intervention_control=intervention_schema,
            governance_escalation_routing=escalation_schema,
            explainability_snapshot=snapshot_schema,
            executive_override_mechanism=override_schema,
            decision_audit_trail=audit_schema,
            enterprise_governance_human_in_loop_gate=gate_schema,
            overall_oversight_score=overall_score,
            summary=f"Human Oversight assessment completed. Overall score: {(overall_score * 100):.1f}%",
        )

    def _compute_overall_score(
        self,
        approval_rate: float,
        intervention_acceptance_rate: float,
        routing_accuracy: float,
        explainability_score: float,
        override_schema,
        audit_completeness: float,
        gate_schema,
    ) -> float:
        scores: list[float] = [
            approval_rate,
            intervention_acceptance_rate,
            routing_accuracy,
            explainability_score,
            audit_completeness,
        ]
        # Gate contribution based on check ratios
        total_gate_checks = gate_schema.gate_checks_passed + gate_schema.gate_checks_failed
        if total_gate_checks > 0:
            gate_score = gate_schema.gate_checks_passed / total_gate_checks
        else:
            gate_score = 0.5
        scores.append(gate_score)

        return sum(scores) / len(scores)
