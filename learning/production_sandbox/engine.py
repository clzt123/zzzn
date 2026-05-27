from __future__ import annotations

import hashlib
import threading
import uuid
from datetime import datetime
from typing import Optional

from .bounded_controller import BoundedLearningController
from .learning_approval import LearningApprovalWorkflowEngine
from .policy_evolution import PolicyEvolutionGovernanceEngine
from .prompt_lineage import AdaptivePromptLineageTracker
from .replay_verifier import ReplayVerificationEngine
from .rollback_verifier import RollbackVerificationEngine
from .schemas import ProductionSandboxReport
from .tenant_enforcer import TenantIsolationEnforcer

PREFIX = "LPS"


class ProductionSandboxEngine:
    """Singleton orchestration engine for production sandbox assessment."""

    _instance: Optional[ProductionSandboxEngine] = None
    _lock: threading.Lock = threading.Lock()

    def __init__(self) -> None:
        self.approval_engine = LearningApprovalWorkflowEngine()
        self.policy_engine = PolicyEvolutionGovernanceEngine()
        self.lineage_tracker = AdaptivePromptLineageTracker()
        self.replay_verifier = ReplayVerificationEngine()
        self.rollback_verifier = RollbackVerificationEngine()
        self.tenant_enforcer = TenantIsolationEnforcer()
        self.bounded_controller = BoundedLearningController()

    @classmethod
    def get_instance(cls) -> ProductionSandboxEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def _generate_report_id(self) -> str:
        return f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

    def _compute_overall_score(
        self,
        approval_rate: Optional[float],
        evolution_fitness: Optional[float],
        replay_success_rate: Optional[float],
        rollback_success_rate: Optional[float],
    ) -> float:
        scores: list[float] = []
        if approval_rate is not None:
            scores.append(approval_rate)
        if evolution_fitness is not None:
            scores.append(evolution_fitness)
        if replay_success_rate is not None:
            scores.append(replay_success_rate)
        if rollback_success_rate is not None:
            scores.append(rollback_success_rate)
        if not scores:
            return 0.0
        return sum(scores) / len(scores)

    def assess(self, data: dict | None = None) -> ProductionSandboxReport:
        data = data or {}

        # Learning Approval Workflow
        approval_data = data.get("learning_approval_workflow", data)
        approval_result = self.approval_engine.run(approval_data if isinstance(approval_data, dict) else data)
        approval = self.approval_engine.to_schema(approval_result)

        # Policy Evolution Governance
        policy_data = data.get("policy_evolution_governance", data)
        policy_result = self.policy_engine.run(policy_data if isinstance(policy_data, dict) else data)
        policy_governance = self.policy_engine.to_schema(policy_result)

        # Adaptive Prompt Lineage
        lineage_data = data.get("adaptive_prompt_lineage", data)
        lineage_result = self.lineage_tracker.run(lineage_data if isinstance(lineage_data, dict) else data)
        lineage = self.lineage_tracker.to_schema(lineage_result)

        # Replay Verification
        replay_data = data.get("replay_verification", data)
        replay_result = self.replay_verifier.run(replay_data if isinstance(replay_data, dict) else data)
        replay = self.replay_verifier.to_schema(replay_result)

        # Rollback Verification
        rollback_data = data.get("rollback_verification", data)
        rollback_result = self.rollback_verifier.run(rollback_data if isinstance(rollback_data, dict) else data)
        rollback = self.rollback_verifier.to_schema(rollback_result)

        # Tenant Isolation Enforcement
        tenant_data = data.get("tenant_isolation_enforcement", data)
        tenant_result = self.tenant_enforcer.run(tenant_data if isinstance(tenant_data, dict) else data)
        tenant = self.tenant_enforcer.to_schema(tenant_result)

        # Bounded Learning Control
        bounded_data = data.get("bounded_learning_control", data)
        bounded_result = self.bounded_controller.run(bounded_data if isinstance(bounded_data, dict) else data)
        bounded = self.bounded_controller.to_schema(bounded_result)

        overall = self._compute_overall_score(
            approval.approval_rate,
            policy_governance.evolution_fitness,
            replay.replay_success_rate,
            rollback.rollback_success_rate,
        )

        report_id = self._generate_report_id()

        return ProductionSandboxReport(
            report_id=report_id,
            generated_at=datetime.utcnow(),
            learning_approval_workflow=approval,
            policy_evolution_governance=policy_governance,
            adaptive_prompt_lineage=lineage,
            replay_verification=replay,
            rollback_verification=rollback,
            tenant_isolation_enforcement=tenant,
            bounded_learning_control=bounded,
            overall_sandbox_score=overall,
            summary=f"Production sandbox assessment completed with overall score: {overall:.4f}",
        )
