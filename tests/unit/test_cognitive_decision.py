"""tests/unit/test_cognitive_decision.py — tests for cognitive decision layer"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from cognitive.decision.schemas import (
    CognitiveDecision,
    DecisionLineage,
    ConfidenceBreakdown,
    PolicyConstraint,
    RecommendedActionPlan,
    DecisionExplanation,
    DecisionReplay,
    CognitiveDecisionReport,
)
from cognitive.decision.decision_tree import StrategicIncidentPrioritizer
from cognitive.decision.recovery_selector import AdaptiveRecoverySelector
from cognitive.decision.tradeoff_analyzer import OperationalTradeoffAnalyzer
from cognitive.decision.cost_balancer import ReliabilityCostBalancer
from cognitive.decision.governance_scorer import GovernanceAwareScorer
from cognitive.decision.confidence_ranker import ConfidenceWeightedRanker
from cognitive.decision.engine import CognitiveDecisionEngine
from cognitive.decision.reporter import CognitiveDecisionReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestCognitiveDecisionSchemas:
    def test_decision_defaults(self):
        d = CognitiveDecision(decision_id="CD-001")
        assert d.decision_type == "prioritization"
        assert d.confidence == 50.0
        assert d.decision_label == ""
        assert d.policy_constraints_applied == []

    def test_lineage_defaults(self):
        dl = DecisionLineage(lineage_id="DL-001", decision_ref="CD-001")
        assert dl.parent_lineage is None
        assert dl.path_length == 0
        assert dl.branching_factor == 0

    def test_confidence_breakdown_defaults(self):
        cb = ConfidenceBreakdown(breakdown_id="CB-001", decision_ref="CD-001")
        assert cb.data_quality_score == 50.0
        assert cb.model_certainty == 50.0
        assert cb.composite_confidence == 50.0

    def test_policy_constraint_defaults(self):
        pc = PolicyConstraint(constraint_id="PC-001", policy_ref="POL-001")
        assert pc.constraint_type == "soft"
        assert pc.rule == ""

    def test_action_plan_defaults(self):
        ap = RecommendedActionPlan(plan_id="AP-001", decision_ref="CD-001")
        assert ap.actions == []
        assert ap.estimated_time_to_recovery == 0.0
        assert ap.fallback_plan is None

    def test_explanation_defaults(self):
        exp = DecisionExplanation(explanation_id="EX-001", decision_ref="CD-001")
        assert exp.natural_language == ""
        assert exp.key_factors == []

    def test_replay_defaults(self):
        rp = DecisionReplay(replay_id="RP-001", decision_ref="CD-001")
        assert rp.seed == 0
        assert rp.deterministic is False
        assert rp.replayed_at is None

    def test_report_version(self):
        report = CognitiveDecisionReport(report_id="CD-TEST")
        assert report.__version__ == "1.0.0"
        assert report.overall_confidence == 50.0


# ---------------------------------------------------------------------------
# StrategicIncidentPrioritizer
# ---------------------------------------------------------------------------

class TestStrategicIncidentPrioritizer:
    def test_prioritize_by_severity(self):
        prioritizer = StrategicIncidentPrioritizer()
        incidents = [
            {"incident_id": "INC-1", "severity": "low", "impact": 30, "urgency": 30, "blast_radius": 1, "affected_regions": 1},
            {"incident_id": "INC-2", "severity": "critical", "impact": 90, "urgency": 90, "blast_radius": 3, "affected_regions": 3},
            {"incident_id": "INC-3", "severity": "high", "impact": 60, "urgency": 60, "blast_radius": 2, "affected_regions": 2},
        ]
        result = prioritizer.prioritize(incidents)
        assert len(result) == 3
        assert result[0]["incident_id"] == "INC-2"
        assert result[0]["priority_score"] > result[1]["priority_score"]
        assert result[-1]["incident_id"] == "INC-1"

    def test_top_incidents(self):
        prioritizer = StrategicIncidentPrioritizer()
        incidents = [
            {"incident_id": f"INC-{i}", "severity": "medium", "impact": i * 10, "urgency": i * 10, "blast_radius": 1, "affected_regions": 1}
            for i in range(1, 6)
        ]
        top3 = prioritizer.top_incidents(incidents, n=3)
        assert len(top3) == 3
        assert top3[0]["incident_id"] == "INC-5"

    def test_empty_incidents(self):
        prioritizer = StrategicIncidentPrioritizer()
        result = prioritizer.prioritize([])
        assert result == []

    def test_to_decision(self):
        prioritizer = StrategicIncidentPrioritizer()
        incident = {"incident_id": "INC-X", "severity": "critical", "impact": 95, "urgency": 80, "blast_radius": 5, "affected_regions": 3, "priority_score": 85.0}
        decision = prioritizer.to_decision(incident, 1)
        assert isinstance(decision, CognitiveDecision)
        assert decision.decision_type == "prioritization"
        assert "INC-X" in decision.decision_label


# ---------------------------------------------------------------------------
# AdaptiveRecoverySelector
# ---------------------------------------------------------------------------

class TestAdaptiveRecoverySelector:
    def test_select_best_strategy(self):
        selector = AdaptiveRecoverySelector()
        strategies = [
            {"name": "rolling-restart", "estimated_recovery_time": 30, "success_rate": 80, "risk_level": 20, "resource_cost": 30},
            {"name": "blue-green", "estimated_recovery_time": 5, "success_rate": 95, "risk_level": 10, "resource_cost": 50},
            {"name": "full-failover", "estimated_recovery_time": 2, "success_rate": 99, "risk_level": 5, "resource_cost": 70},
        ]
        selected = selector.select({}, strategies)
        assert selected is not None
        assert selected["name"] == "full-failover"

    def test_rank_strategies(self):
        selector = AdaptiveRecoverySelector()
        strategies = [
            {"name": "slow-recovery", "estimated_recovery_time": 120, "success_rate": 50, "risk_level": 60, "resource_cost": 30},
            {"name": "fast-recovery", "estimated_recovery_time": 5, "success_rate": 95, "risk_level": 10, "resource_cost": 50},
        ]
        ranked = selector.rank_strategies({}, strategies)
        assert len(ranked) == 2
        assert ranked[0]["name"] == "fast-recovery"

    def test_select_empty_strategies(self):
        selector = AdaptiveRecoverySelector()
        selected = selector.select({}, [])
        assert selected is None

    def test_to_decision(self):
        selector = AdaptiveRecoverySelector()
        selected = {"name": "blue-green", "estimated_recovery_time": 5, "success_rate": 95, "risk_level": 10, "selection_score": 90.0}
        decision = selector.to_decision({}, selected, 3)
        assert isinstance(decision, CognitiveDecision)
        assert decision.decision_type == "recovery"
        assert "blue-green" in decision.decision_label


# ---------------------------------------------------------------------------
# OperationalTradeoffAnalyzer
# ---------------------------------------------------------------------------

class TestOperationalTradeoffAnalyzer:
    def test_analyze_tradeoffs(self):
        analyzer = OperationalTradeoffAnalyzer()
        options = [
            {"name": "high-perf", "reliability": 70, "cost": 80, "performance": 95, "security": 60, "maintainability": 50, "scalability": 70},
            {"name": "balanced", "reliability": 80, "cost": 70, "performance": 80, "security": 70, "maintainability": 70, "scalability": 70},
        ]
        results = analyzer.analyze(options)
        assert len(results) == 2
        assert results[0]["tradeoff_score"] > 0

    def test_best_option(self):
        analyzer = OperationalTradeoffAnalyzer()
        options = [
            {"name": "option-a", "reliability": 50, "cost": 50, "performance": 50, "security": 50, "maintainability": 50, "scalability": 50},
            {"name": "option-b", "reliability": 90, "cost": 90, "performance": 90, "security": 90, "maintainability": 90, "scalability": 90},
        ]
        best = analyzer.best_option(options)
        assert best is not None
        assert best["name"] == "option-b"

    def test_custom_weights(self):
        analyzer = OperationalTradeoffAnalyzer()
        options = [
            {"name": "cheap", "reliability": 30, "cost": 95, "performance": 50, "security": 50, "maintainability": 50, "scalability": 50},
            {"name": "reliable", "reliability": 95, "cost": 20, "performance": 50, "security": 50, "maintainability": 50, "scalability": 50},
        ]
        cost_heavy = analyzer.analyze(options, weights={"cost": 1.0})
        reliability_heavy = analyzer.analyze(options, weights={"reliability": 1.0})
        assert cost_heavy[0]["name"] == "cheap"
        assert reliability_heavy[0]["name"] == "reliable"

    def test_pareto_frontier(self):
        analyzer = OperationalTradeoffAnalyzer()
        options = [
            {"name": "a", "reliability": 90, "cost": 30, "performance": 80, "tradeoff_score": 75.0},
            {"name": "b", "reliability": 50, "cost": 90, "performance": 50, "tradeoff_score": 65.0},
        ]
        frontier = analyzer.pareto_frontier(options)
        assert len(frontier) >= 1

    def test_to_decision(self):
        analyzer = OperationalTradeoffAnalyzer()
        chosen = {"name": "best-option", "tradeoff_score": 85.0}
        decision = analyzer.to_decision(chosen, 3)
        assert isinstance(decision, CognitiveDecision)
        assert decision.decision_type == "tradeoff"


# ---------------------------------------------------------------------------
# ReliabilityCostBalancer
# ---------------------------------------------------------------------------

class TestReliabilityCostBalancer:
    def test_balance_healthy(self):
        balancer = ReliabilityCostBalancer()
        result = balancer.balance(
            reliability_target=99.9,
            cost_constraints={"monthly_budget": 10000.0, "current_cost": 5000.0, "current_reliability": 99.95, "sla_minimum": 99.0},
        )
        assert result["balancing_score"] > 80
        assert result["reliability_gap"] == 0.0

    def test_balance_under_sla(self):
        balancer = ReliabilityCostBalancer()
        result = balancer.balance(
            reliability_target=99.9,
            cost_constraints={"monthly_budget": 5000.0, "current_cost": 6000.0, "current_reliability": 98.0, "sla_minimum": 99.0},
        )
        assert result["balancing_score"] < 50
        assert len(result["recommendations"]) > 0

    def test_compare_scenarios(self):
        balancer = ReliabilityCostBalancer()
        scenarios = [
            {"name": "scenario-a", "reliability_target": 99.9, "monthly_budget": 10000, "current_cost": 5000, "current_reliability": 99.9, "sla_minimum": 99.0},
            {"name": "scenario-b", "reliability_target": 99.99, "monthly_budget": 5000, "current_cost": 6000, "current_reliability": 98.0, "sla_minimum": 99.5},
        ]
        results = balancer.compare_scenarios(scenarios)
        assert len(results) == 2
        assert results[0]["name"] == "scenario-a"

    def test_to_decision(self):
        balancer = ReliabilityCostBalancer()
        result = balancer.balance(reliability_target=99.9)
        decision = balancer.to_decision(result)
        assert isinstance(decision, CognitiveDecision)
        assert decision.decision_type == "cost_benefit"


# ---------------------------------------------------------------------------
# GovernanceAwareScorer
# ---------------------------------------------------------------------------

class TestGovernanceAwareScorer:
    def test_score_compliant(self):
        scorer = GovernanceAwareScorer()
        result = scorer.score(
            decision_candidate={"candidate_id": "C1", "base_score": 80.0, "reliability": 95},
            governance_rules=[
                {"rule_id": "G1", "field": "reliability", "type": "hard", "threshold": 90, "penalty": 20},
            ],
        )
        assert result["compliant"] is True
        assert result["violation_count"] == 0

    def test_score_violation(self):
        scorer = GovernanceAwareScorer()
        result = scorer.score(
            decision_candidate={"candidate_id": "C2", "base_score": 80.0, "reliability": 70},
            governance_rules=[
                {"rule_id": "G1", "field": "reliability", "type": "hard", "threshold": 90, "penalty": 20},
            ],
        )
        assert result["compliant"] is False
        assert result["violation_count"] == 1
        assert result["governance_score"] < result["base_score"]

    def test_soft_violation_half_penalty(self):
        scorer = GovernanceAwareScorer()
        hard_result = scorer.score(
            decision_candidate={"candidate_id": "C3", "base_score": 80.0, "reliability": 70},
            governance_rules=[{"rule_id": "G1", "field": "reliability", "type": "hard", "threshold": 90, "penalty": 20}],
        )
        soft_result = scorer.score(
            decision_candidate={"candidate_id": "C3", "base_score": 80.0, "reliability": 70},
            governance_rules=[{"rule_id": "G1", "field": "reliability", "type": "soft", "threshold": 90, "penalty": 20}],
        )
        assert soft_result["governance_score"] > hard_result["governance_score"]

    def test_to_constraints(self):
        scorer = GovernanceAwareScorer()
        rules = [{"rule_id": "G1", "field": "reliability", "type": "hard", "threshold": 90, "penalty": 20}]
        constraints = scorer.to_constraints(rules)
        assert len(constraints) == 1
        assert isinstance(constraints[0], PolicyConstraint)
        assert constraints[0].policy_ref == "G1"

    def test_to_decision(self):
        scorer = GovernanceAwareScorer()
        result = scorer.score(
            decision_candidate={"candidate_id": "C1", "base_score": 80.0, "reliability": 95},
            governance_rules=[{"rule_id": "G1", "field": "reliability", "type": "hard", "threshold": 90, "penalty": 20}],
        )
        decision = scorer.to_decision(result)
        assert isinstance(decision, CognitiveDecision)
        assert decision.decision_type == "governance"


# ---------------------------------------------------------------------------
# ConfidenceWeightedRanker
# ---------------------------------------------------------------------------

class TestConfidenceWeightedRanker:
    def test_rank_with_confidence(self):
        ranker = ConfidenceWeightedRanker()
        candidates = [
            {"name": "option-a", "base_score": 90},
            {"name": "option-b", "base_score": 70},
        ]
        ranked = ranker.rank(candidates)
        assert len(ranked) == 2
        assert ranked[0]["name"] == "option-a"
        assert ranked[0]["weighted_score"] > ranked[1]["weighted_score"]
        assert ranked[0]["composite_confidence"] > 0

    def test_rank_high_confidence_boosts(self):
        ranker = ConfidenceWeightedRanker()
        candidates = [{"name": "solid", "base_score": 85}]
        ranked_high = ranker.rank(
            candidates,
            confidence_data={"data_quality": 95, "model_certainty": 95, "historical_accuracy": 95, "environmental_stability": 95},
        )
        ranked_low = ranker.rank(
            candidates,
            confidence_data={"data_quality": 30, "model_certainty": 30, "historical_accuracy": 30, "environmental_stability": 30},
        )
        assert ranked_high[0]["weighted_score"] > ranked_low[0]["weighted_score"]

    def test_breakdown(self):
        ranker = ConfidenceWeightedRanker()
        breakdown = ranker.breakdown(
            "CD-001",
            confidence_data={"data_quality": 80, "model_certainty": 70, "historical_accuracy": 90, "environmental_stability": 60},
        )
        assert isinstance(breakdown, ConfidenceBreakdown)
        assert breakdown.data_quality_score == 80
        assert breakdown.composite_confidence > 0

    def test_to_decision(self):
        ranker = ConfidenceWeightedRanker()
        entry = {"name": "top-candidate", "weighted_score": 85.0, "composite_confidence": 80.0}
        decision = ranker.to_decision(entry, 1)
        assert isinstance(decision, CognitiveDecision)
        assert decision.decision_type == "ranking"
        assert decision.confidence == 80.0


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestCognitiveDecisionEngine:
    def test_singleton(self):
        e1 = CognitiveDecisionEngine.get_instance()
        e2 = CognitiveDecisionEngine.get_instance()
        assert e1 is e2
        CognitiveDecisionEngine.reset_instance()

    def test_assess_with_incidents(self):
        engine = CognitiveDecisionEngine()
        report = engine.assess(data={
            "incidents": [
                {"incident_id": "INC-A", "severity": "critical", "impact": 90, "urgency": 90, "blast_radius": 3, "affected_regions": 3},
                {"incident_id": "INC-B", "severity": "low", "impact": 20, "urgency": 20, "blast_radius": 1, "affected_regions": 1},
            ],
        })
        assert isinstance(report, CognitiveDecisionReport)
        assert len(report.decisions) >= 2
        assert len(report.lineages) >= 2
        assert len(report.explanations) >= 2
        assert report.overall_confidence > 0
        CognitiveDecisionEngine.reset_instance()

    def test_assess_full_pipeline(self):
        engine = CognitiveDecisionEngine()
        report = engine.assess(data={
            "incidents": [
                {"incident_id": "INC-001", "severity": "high", "impact": 70, "urgency": 80, "blast_radius": 2, "affected_regions": 2},
            ],
            "recovery_incident": {"incident_id": "INC-001", "severity": "high"},
            "recovery_strategies": [
                {"name": "rolling-restart", "estimated_recovery_time": 30, "success_rate": 80, "risk_level": 20, "resource_cost": 30},
                {"name": "full-failover", "estimated_recovery_time": 2, "success_rate": 99, "risk_level": 5, "resource_cost": 70},
            ],
            "tradeoff_options": [
                {"name": "high-perf", "reliability": 70, "cost": 80, "performance": 95, "security": 60, "maintainability": 50, "scalability": 70},
            ],
            "cost_data": {"reliability_target": 99.9, "constraints": {"monthly_budget": 10000, "current_cost": 5000, "current_reliability": 99.9, "sla_minimum": 99.0}},
            "governance_candidate": {"candidate_id": "C1", "base_score": 85.0, "security": 95},
            "governance_rules": [{"rule_id": "G1", "field": "security", "type": "hard", "threshold": 90, "penalty": 15}],
            "ranking_candidates": [
                {"name": "top", "base_score": 90},
                {"name": "runner", "base_score": 75},
            ],
            "ranking_confidence": {"data_quality": 85, "model_certainty": 80, "historical_accuracy": 90, "environmental_stability": 70},
        })
        assert isinstance(report, CognitiveDecisionReport)
        assert len(report.decisions) > 0
        assert len(report.action_plans) > 0
        assert len(report.summary) > 0
        CognitiveDecisionEngine.reset_instance()

    def test_assess_empty(self):
        engine = CognitiveDecisionEngine()
        report = engine.assess({})
        assert isinstance(report, CognitiveDecisionReport)
        assert report.summary == "No data available"
        assert report.overall_confidence == 50.0
        CognitiveDecisionEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestCognitiveDecisionReporter:
    def _make_report(self) -> CognitiveDecisionReport:
        decisions = [
            CognitiveDecision(
                decision_id="CD-DEC-001", decision_type="prioritization",
                decision_label="Priority 1: INC-A", selected_option="INC-A",
                confidence=85.0, rationale="Top priority incident",
            ),
            CognitiveDecision(
                decision_id="CD-DEC-002", decision_type="recovery",
                decision_label="Recovery: full-failover", selected_option="full-failover",
                confidence=92.0, rationale="Best recovery strategy",
            ),
        ]
        lineages = [
            DecisionLineage(
                lineage_id="CD-DEC-001-lineage", decision_ref="CD-DEC-001",
                path_length=1, branching_factor=0, content_address="sha256:abcdef1234567890",
            ),
        ]
        breakdowns = [
            ConfidenceBreakdown(
                breakdown_id="CB-001", decision_ref="CD-DEC-001",
                data_quality_score=85, model_certainty=80, historical_accuracy=90,
                environmental_stability=70, composite_confidence=81.5,
            ),
        ]
        action_plans = [
            RecommendedActionPlan(
                plan_id="CD-DEC-002-plan", decision_ref="CD-DEC-002",
                actions=[{"step": 1, "action": "Execute full-failover"}],
                estimated_time_to_recovery=2.0, risk_of_action=5.0,
            ),
        ]
        explanations = [
            DecisionExplanation(
                explanation_id="CD-DEC-001-expl", decision_ref="CD-DEC-001",
                natural_language="Incident INC-A was prioritized as #1.",
                key_factors=["severity=critical"], tradeoffs_considered=["impact=90"],
            ),
        ]
        return CognitiveDecisionReport(
            report_id="CD-TEST-001",
            decisions=decisions,
            lineages=lineages,
            confidence_breakdowns=breakdowns,
            action_plans=action_plans,
            explanations=explanations,
            summary="Test cognitive decision report.",
            overall_confidence=88.5,
        )

    def test_export_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CognitiveDecisionReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "CD-TEST-001"
            assert len(data["decisions"]) == 2

    def test_export_markdown(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CognitiveDecisionReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "Cognitive Decision Report" in content
            assert "INC-A" in content
            assert "Summary" in content

    def test_export_html(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CognitiveDecisionReporter(output_dir=tmpdir)
            path = reporter.export_html(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "<!DOCTYPE html>" in content
            assert "Cognitive Decision Report" in content
