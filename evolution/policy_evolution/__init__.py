from __future__ import annotations

"""Policy Evolution package — Autonomous policy mutation, simulation, and governance."""

from evolution.policy_evolution.schemas import (
    ConflictDetectionResult,
    ConstitutionalInheritance,
    FormalGuardrail,
    PolicyEvolutionLineage,
    PolicyEvolutionReport,
    PolicyRollbackNode,
    PolicySimulationRun,
    ProvablySafeMutation,
)
from evolution.policy_evolution.safe_mutation import ProvablySafeMutationEngine
from evolution.policy_evolution.constitutional_inheritance import ConstitutionalInheritanceTracker
from evolution.policy_evolution.conflict_detector import AutomaticConflictDetector
from evolution.policy_evolution.simulator import PolicySimulationVerifier
from evolution.policy_evolution.rollback_graph import PolicyRollbackGraphManager
from evolution.policy_evolution.lineage import PolicyEvolutionLineageTracker
from evolution.policy_evolution.guardrail import FormalGuardrailEnforcer
from evolution.policy_evolution.engine import PolicyEvolutionEngine
from evolution.policy_evolution.reporter import PolicyEvolutionReporter

__version__: str = "1.0.0"

__all__ = [
    "ProvablySafeMutation",
    "ConstitutionalInheritance",
    "ConflictDetectionResult",
    "PolicySimulationRun",
    "PolicyRollbackNode",
    "PolicyEvolutionLineage",
    "FormalGuardrail",
    "PolicyEvolutionReport",
    "ProvablySafeMutationEngine",
    "ConstitutionalInheritanceTracker",
    "AutomaticConflictDetector",
    "PolicySimulationVerifier",
    "PolicyRollbackGraphManager",
    "PolicyEvolutionLineageTracker",
    "FormalGuardrailEnforcer",
    "PolicyEvolutionEngine",
    "PolicyEvolutionReporter",
]
