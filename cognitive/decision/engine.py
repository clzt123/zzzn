"""cognitive/decision/engine — singleton cognitive decision engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

from cognitive.decision.schemas import (
    CognitiveDecision,
    CognitiveDecisionReport,
    ConfidenceBreakdown,
    DecisionExplanation,
    DecisionLineage,
    DecisionReplay,
    PolicyConstraint,
    RecommendedActionPlan,
)
from cognitive.decision.decision_tree import StrategicIncidentPrioritizer
from cognitive.decision.recovery_selector import AdaptiveRecoverySelector
from cognitive.decision.tradeoff_analyzer import OperationalTradeoffAnalyzer
from cognitive.decision.cost_balancer import ReliabilityCostBalancer
from cognitive.decision.governance_scorer import GovernanceAwareScorer
from cognitive.decision.confidence_ranker import ConfidenceWeightedRanker

PREFIX = "CD"


class CognitiveDecisionEngine:
    """Singleton engine composing all cognitive decision analyzers and producing a unified report."""

    _instance: CognitiveDecisionEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.prioritizer = StrategicIncidentPrioritizer()
        self.recovery_selector = AdaptiveRecoverySelector()
        self.tradeoff_analyzer = OperationalTradeoffAnalyzer()
        self.cost_balancer = ReliabilityCostBalancer()
        self.governance_scorer = GovernanceAwareScorer()
        self.confidence_ranker = ConfidenceWeightedRanker()

    @classmethod
    def get_instance(cls) -> CognitiveDecisionEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict | None = None) -> CognitiveDecisionReport:
        data = data or {}

        all_decisions: list[CognitiveDecision] = []
        all_lineages: list[DecisionLineage] = []
        all_breakdowns: list[ConfidenceBreakdown] = []
        all_constraints: list[PolicyConstraint] = []
        all_action_plans: list[RecommendedActionPlan] = []
        all_explanations: list[DecisionExplanation] = []
        all_replays: list[DecisionReplay] = []

        # 1. Incident Prioritization
        incidents = data.get("incidents", [])
        prioritized = self.prioritizer.prioritize(incidents)
        for i, inc in enumerate(prioritized, 1):
            decision = self.prioritizer.to_decision(inc, i)
            all_decisions.append(decision)
            lineage = self._build_lineage(decision)
            all_lineages.append(lineage)
            explanation = self._build_explanation(decision, inc)
            all_explanations.append(explanation)

        # 2. Recovery Strategy Selection
        recovery_incident = data.get("recovery_incident", {})
        recovery_strategies = data.get("recovery_strategies", [])
        selected_strategy = self.recovery_selector.select(recovery_incident, recovery_strategies)
        if selected_strategy:
            decision = self.recovery_selector.to_decision(recovery_incident, selected_strategy, len(recovery_strategies))
            all_decisions.append(decision)
            all_lineages.append(self._build_lineage(decision))
            all_explanations.append(self._build_explanation(decision, selected_strategy))
            all_action_plans.append(self._build_action_plan(decision, selected_strategy))

        # 3. Tradeoff Analysis
        tradeoff_options = data.get("tradeoff_options", [])
        tradeoff_weights = data.get("tradeoff_weights")
        tradeoffs = self.tradeoff_analyzer.analyze(tradeoff_options, tradeoff_weights)
        if tradeoffs:
            best = tradeoffs[0]
            decision = self.tradeoff_analyzer.to_decision(best, len(tradeoffs))
            all_decisions.append(decision)
            all_lineages.append(self._build_lineage(decision))
            all_explanations.append(self._build_explanation(decision, best))

        # 4. Cost-Benefit Balancing
        cost_data = data.get("cost_data", {})
        if cost_data:
            balance_result = self.cost_balancer.balance(
                reliability_target=cost_data.get("reliability_target", 99.9),
                cost_constraints=cost_data.get("constraints", {}),
            )
            decision = self.cost_balancer.to_decision(balance_result)
            all_decisions.append(decision)
            all_lineages.append(self._build_lineage(decision))
            all_explanations.append(self._build_explanation(decision, balance_result))

        # 5. Governance Scoring
        governance_candidate = data.get("governance_candidate", {})
        governance_rules = data.get("governance_rules", [])
        if governance_candidate:
            gov_result = self.governance_scorer.score(governance_candidate, governance_rules)
            decision = self.governance_scorer.to_decision(gov_result)
            all_decisions.append(decision)
            all_lineages.append(self._build_lineage(decision))
            all_explanations.append(self._build_explanation(decision, gov_result))
            all_constraints.extend(self.governance_scorer.to_constraints(governance_rules))

        # 6. Confidence-Weighted Ranking
        ranking_candidates = data.get("ranking_candidates", [])
        ranking_confidence = data.get("ranking_confidence", {})
        if ranking_candidates:
            ranked = self.confidence_ranker.rank(ranking_candidates, ranking_confidence)
            for i, entry in enumerate(ranked, 1):
                decision = self.confidence_ranker.to_decision(entry, i)
                all_decisions.append(decision)
                all_lineages.append(self._build_lineage(decision))
                all_explanations.append(self._build_explanation(decision, entry))
                breakdown = self.confidence_ranker.breakdown(decision.decision_id, ranking_confidence)
                all_breakdowns.append(breakdown)
                all_replays.append(self._build_replay(decision, entry))

        # Compute overall confidence
        if all_decisions:
            overall_confidence = sum(d.confidence for d in all_decisions) / len(all_decisions)
        else:
            overall_confidence = 50.0

        # Build summary
        summary_parts: list[str] = []
        if prioritized:
            summary_parts.append(f"Prioritized {len(prioritized)} incidents, top: {prioritized[0].get('incident_id', 'N/A')}")
        if selected_strategy:
            summary_parts.append(f"Selected recovery: {selected_strategy.get('name', 'N/A')}")
        if tradeoffs:
            summary_parts.append(f"Tradeoff winner: {tradeoffs[0].get('name', 'N/A')}")
        if cost_data:
            summary_parts.append("Cost-benefit analysis complete")
        if governance_candidate:
            summary_parts.append(f"Governance: {gov_result.get('violation_count', 0)} violations" if governance_candidate else "")
        if ranking_candidates:
            summary_parts.append(f"Confidence ranking: {len(ranking_candidates)} candidates")

        summary = "; ".join(summary_parts) if summary_parts else "No data available"

        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return CognitiveDecisionReport(
            report_id=report_id,
            decisions=all_decisions,
            lineages=all_lineages,
            confidence_breakdowns=all_breakdowns,
            policy_constraints=all_constraints,
            action_plans=all_action_plans,
            explanations=all_explanations,
            replays=all_replays,
            summary=summary,
            overall_confidence=round(overall_confidence, 2),
        )

    # ------------------------------------------------------------------
    # Internal builders
    # ------------------------------------------------------------------

    def _build_lineage(self, decision: CognitiveDecision) -> DecisionLineage:
        import hashlib

        snapshot = decision.model_dump_json()
        content_hash = hashlib.sha256(snapshot.encode()).hexdigest()

        return DecisionLineage(
            lineage_id=f"{decision.decision_id}-lineage",
            decision_ref=decision.decision_id,
            parent_lineage=None,
            input_snapshot_hash=content_hash,
            path_length=1,
            branching_factor=0,
            node_ids=[decision.decision_id],
            content_address=f"sha256:{content_hash[:16]}",
        )

    def _build_explanation(self, decision: CognitiveDecision, context: dict) -> DecisionExplanation:
        return DecisionExplanation(
            explanation_id=f"{decision.decision_id}-expl",
            decision_ref=decision.decision_id,
            natural_language=f"Decision '{decision.decision_label}' was made with confidence {decision.confidence:.1f}%.",
            key_factors=list(context.keys())[:5] if context else [],
            tradeoffs_considered=[f"{k}={v}" for k, v in list(context.items())[:3]],
            alternatives_rejected=[],
        )

    def _build_action_plan(self, decision: CognitiveDecision, strategy: dict) -> RecommendedActionPlan:
        return RecommendedActionPlan(
            plan_id=f"{decision.decision_id}-plan",
            decision_ref=decision.decision_id,
            actions=[{"step": 1, "action": f"Execute: {strategy.get('name', 'unknown')}", "strategy": strategy}],
            estimated_time_to_recovery=strategy.get("estimated_recovery_time", 30.0),
            risk_of_action=strategy.get("risk_level", 10.0),
        )

    def _build_replay(self, decision: CognitiveDecision, entry: dict) -> DecisionReplay:
        seed = hash(decision.decision_id) & 0x7FFFFFFF
        return DecisionReplay(
            replay_id=f"{decision.decision_id}-replay",
            decision_ref=decision.decision_id,
            seed=seed,
            input_snapshot=entry,
            output_snapshot=decision.model_dump(),
            deterministic=True,
        )
