"""cognitive/policy/engine — singleton policy intelligence engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

from cognitive.policy.schemas import (
    GovernanceImpactAnalysis,
    PolicyConflictAnalysis,
    PolicyDependencyGraph,
    PolicyIntelligenceReport,
    PolicyPropagationSimulation,
    PolicyReasoning,
    SemanticPolicyValidation,
)
from cognitive.policy.reasoner import PolicyReasoner
from cognitive.policy.conflict_analyzer import PolicyConflictAnalyzer
from cognitive.policy.propagation_simulator import PropagationSimulator
from cognitive.policy.governance_impact import GovernanceImpactAnalyzer
from cognitive.policy.semantic_validator import SemanticPolicyValidator
from cognitive.policy.dependency_grapher import PolicyDependencyGrapher

PREFIX = "CP"


class PolicyIntelligenceEngine:
    """Singleton engine composing all policy intelligence analyzers and producing a unified report."""

    _instance: PolicyIntelligenceEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.reasoner = PolicyReasoner()
        self.conflict_analyzer = PolicyConflictAnalyzer()
        self.propagation_simulator = PropagationSimulator()
        self.governance_impact = GovernanceImpactAnalyzer()
        self.semantic_validator = SemanticPolicyValidator()
        self.dependency_grapher = PolicyDependencyGrapher()

    @classmethod
    def get_instance(cls) -> PolicyIntelligenceEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict | None = None) -> PolicyIntelligenceReport:
        data = data or {}

        all_reasoning: list[PolicyReasoning] = []
        all_conflicts: list[PolicyConflictAnalysis] = []
        all_propagations: list[PolicyPropagationSimulation] = []
        all_governance: list[GovernanceImpactAnalysis] = []
        all_validations: list[SemanticPolicyValidation] = []
        all_graphs: list[PolicyDependencyGraph] = []

        # 1. Policy Reasoning
        policies = data.get("policies", [])
        context = data.get("context", {})
        for policy in policies:
            result = self.reasoner.reason(policy, context)
            all_reasoning.append(self.reasoner.to_schema(result))

        # 2. Conflict Analysis
        if len(policies) >= 2:
            conflicts = self.conflict_analyzer.analyze(policies)
            for c in conflicts:
                all_conflicts.append(self.conflict_analyzer.to_schema(c))

        # 3. Propagation Simulation
        source_policy = data.get("source_policy", "")
        dep_graph = data.get("dependency_graph", {})
        region_weights = data.get("region_weights", {})
        if source_policy:
            prop_result = self.propagation_simulator.simulate(source_policy, dep_graph, region_weights)
            all_propagations.append(self.propagation_simulator.to_schema(prop_result))

        # 4. Governance Impact
        policy_change = data.get("policy_change", "")
        current_state = data.get("current_state", {})
        proposed_state = data.get("proposed_state", {})
        if policy_change:
            gov_result = self.governance_impact.analyze(policy_change, current_state, proposed_state)
            all_governance.append(self.governance_impact.to_schema(gov_result))

        # 5. Semantic Validation
        for policy in policies:
            val_result = self.semantic_validator.validate(policy)
            all_validations.append(self.semantic_validator.to_schema(val_result))

        # 6. Dependency Graph
        dependencies = data.get("dependencies", {})
        if policies or dependencies:
            graph_result = self.dependency_grapher.build_graph(policies, dependencies)
            all_graphs.append(self.dependency_grapher.to_schema(graph_result))

        # Compute overall health
        health_scores: list[float] = []
        for r in all_reasoning:
            health_scores.append(r.confidence)
        for v in all_validations:
            health_scores.append(100.0 if v.valid else 0.0)
        overall_health = sum(health_scores) / len(health_scores) if health_scores else 50.0

        # Build summary
        summary_parts: list[str] = []
        if all_reasoning:
            compliant = sum(1 for r in all_reasoning if r.confidence >= 80)
            summary_parts.append(f"{compliant}/{len(all_reasoning)} policies compliant")
        if all_conflicts:
            critical_conflicts = sum(1 for c in all_conflicts if c.severity == "critical")
            summary_parts.append(f"{len(all_conflicts)} conflicts ({critical_conflicts} critical)")
        if all_propagations:
            summary_parts.append(f"Propagation impact: {all_propagations[0].estimated_impact_score:.1f}/100")
        if all_validations:
            valid_count = sum(1 for v in all_validations if v.valid)
            summary_parts.append(f"{valid_count}/{len(all_validations)} policies semantically valid")
        if all_graphs and all_graphs[0].cyclic_dependencies:
            summary_parts.append(f"WARNING: {len(all_graphs[0].cyclic_dependencies)} cyclic dependencies detected")

        summary = "; ".join(summary_parts) if summary_parts else "No data available"

        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return PolicyIntelligenceReport(
            report_id=report_id,
            reasoning_records=all_reasoning,
            conflict_analyses=all_conflicts,
            propagation_simulations=all_propagations,
            governance_impacts=all_governance,
            semantic_validations=all_validations,
            dependency_graphs=all_graphs,
            summary=summary,
            overall_policy_health=round(overall_health, 2),
        )
