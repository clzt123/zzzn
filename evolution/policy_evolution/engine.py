from __future__ import annotations

"""PolicyEvolutionEngine — singleton orchestrating all policy evolution components."""

import threading
from datetime import datetime
from typing import Any, Optional
from uuid import uuid4

from evolution.policy_evolution.schemas import (
    PREFIX,
    PolicyEvolutionReport,
)
from evolution.policy_evolution.safe_mutation import ProvablySafeMutationEngine
from evolution.policy_evolution.constitutional_inheritance import ConstitutionalInheritanceTracker
from evolution.policy_evolution.conflict_detector import AutomaticConflictDetector
from evolution.policy_evolution.simulator import PolicySimulationVerifier
from evolution.policy_evolution.rollback_graph import PolicyRollbackGraphManager
from evolution.policy_evolution.lineage import PolicyEvolutionLineageTracker
from evolution.policy_evolution.guardrail import FormalGuardrailEnforcer


class PolicyEvolutionEngine:
    """Singleton engine that orchestrates all seven policy evolution components.

    Coordinates provably safe mutations, constitutional inheritance tracking,
    conflict detection, policy simulation, rollback management, lineage tracking,
    and formal guardrail enforcement into a unified assessment.

    Uses double-checked locking for thread-safe singleton access.
    """

    _instance: Optional[PolicyEvolutionEngine] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        """Initialize engine with all seven component instances."""
        self._safe_mutation = ProvablySafeMutationEngine()
        self._inheritance_tracker = ConstitutionalInheritanceTracker()
        self._conflict_detector = AutomaticConflictDetector()
        self._simulation_verifier = PolicySimulationVerifier()
        self._rollback_manager = PolicyRollbackGraphManager()
        self._lineage_tracker = PolicyEvolutionLineageTracker()
        self._guardrail_enforcer = FormalGuardrailEnforcer()

    @classmethod
    def get_instance(cls) -> PolicyEvolutionEngine:
        """Get the singleton engine instance with double-checked locking."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """Reset the singleton instance (primarily for testing)."""
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict[str, Any] | None = None) -> PolicyEvolutionReport:
        """Run a full policy evolution assessment across all seven components.

        Parameters
        ----------
        data : dict | None
            Top-level data dict. May contain per-component sub-dicts under keys:
            safe_mutation_data, inheritance_data, conflict_data, simulation_data,
            rollback_data, lineage_data, guardrail_data.
            Also accepts: report_id (str, optional).

        Returns
        -------
        PolicyEvolutionReport
        """
        if data is None:
            data = {}

        # --- Run all 7 components ---
        sm_result = self._safe_mutation.run(data.get("safe_mutation_data"))
        sm_schema = self._safe_mutation.to_schema(sm_result)

        ci_result = self._inheritance_tracker.run(data.get("inheritance_data"))
        ci_schema = self._inheritance_tracker.to_schema(ci_result)

        cd_result = self._conflict_detector.run(data.get("conflict_data"))
        cd_schema = self._conflict_detector.to_schema(cd_result)

        ps_result = self._simulation_verifier.run(data.get("simulation_data"))
        ps_schema = self._simulation_verifier.to_schema(ps_result)

        pr_result = self._rollback_manager.run(data.get("rollback_data"))
        pr_schema = self._rollback_manager.to_schema(pr_result)

        pl_result = self._lineage_tracker.run(data.get("lineage_data"))
        pl_schema = self._lineage_tracker.to_schema(pl_result)

        fg_result = self._guardrail_enforcer.run(data.get("guardrail_data"))
        fg_schema = self._guardrail_enforcer.to_schema(fg_result)

        # --- Compute overall evolution score ---
        scores: list[float] = [
            sm_schema.safety_score,
            ci_schema.constitutional_fidelity,
            round(1.0 - cd_schema.conflict_severity, 4),
            ps_schema.pass_rate,
            1.0 if pr_schema.is_safe_rollback else 0.0,
            pl_schema.lineage_integrity,
            fg_schema.guardrail_satisfaction,
        ]
        overall_evolution_score = round(sum(scores) / len(scores), 4)

        # --- Generate summary ---
        summary = self._generate_summary(
            sm_schema.safety_score,
            ci_schema.constitutional_fidelity,
            cd_schema.conflict_severity,
            ps_schema.pass_rate,
            pr_schema.is_safe_rollback,
            pl_schema.lineage_integrity,
            fg_schema.guardrail_satisfaction,
            overall_evolution_score,
        )

        # --- Build report ---
        report_id = data.get("report_id", "")
        if not report_id:
            report_id = (f"{PREFIX}-RPT-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}"
                         f"-{uuid4().hex[:8]}")

        return PolicyEvolutionReport(
            report_id=report_id,
            safe_mutation=sm_schema,
            constitutional_inheritance=ci_schema,
            conflict_detection=cd_schema,
            policy_simulation=ps_schema,
            rollback_node=pr_schema,
            evolution_lineage=pl_schema,
            formal_guardrail=fg_schema,
            overall_evolution_score=overall_evolution_score,
            summary=summary,
        )

    @staticmethod
    def _generate_summary(
        safety_score: float,
        constitutional_fidelity: float,
        conflict_severity: float,
        pass_rate: float,
        is_safe_rollback: bool,
        lineage_integrity: float,
        guardrail_satisfaction: float,
        overall_score: float,
    ) -> str:
        """Generate a human-readable summary string for the assessment."""

        def rating(score: float, threshold_good: float = 0.8,
                   threshold_warn: float = 0.5) -> str:
            if score >= threshold_good:
                return "EXCELLENT"
            if score >= threshold_warn:
                return "ADEQUATE"
            return "NEEDS_ATTENTION"

        rollback_status = "SAFE" if is_safe_rollback else "UNSAFE"

        lines = [
            f"Policy Evolution Assessment — Overall Score: {overall_score:.2f}",
            f"  Provably Safe Mutation:  {safety_score:.2f} ({rating(safety_score)})",
            f"  Constitutional Fidelity:  {constitutional_fidelity:.2f} ({rating(constitutional_fidelity)})",
            f"  Conflict Detection:       severity={conflict_severity:.2f} ({rating(1.0 - conflict_severity)})",
            f"  Policy Simulation:        pass_rate={pass_rate:.2f} ({rating(pass_rate)})",
            f"  Rollback Safety:          {rollback_status}",
            f"  Lineage Integrity:        {lineage_integrity:.2f} ({rating(lineage_integrity)})",
            f"  Guardrail Satisfaction:   {guardrail_satisfaction:.2f} ({rating(guardrail_satisfaction)})",
        ]

        if overall_score >= 0.8:
            lines.append("\nVerdict: DEPLOYABLE — All critical metrics within acceptable thresholds.")
        elif overall_score >= 0.5:
            lines.append("\nVerdict: CONDITIONAL — Some metrics need improvement before deployment.")
        else:
            lines.append("\nVerdict: BLOCKED — Significant issues must be resolved before deployment.")

        return "\n".join(lines)
