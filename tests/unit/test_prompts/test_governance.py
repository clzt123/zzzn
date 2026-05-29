"""tests for prompts/policies/governance.py"""
import pytest
from orchestrators.prompts.policies.governance import (
    CostTracker,
    ConfidencePolicy,
    AuditPolicy,
    GovernanceConfig,
    get_governance_config,
    get_cost_tracker,
    CostRecord,
    TokenUsage,
)


class TestCostTracker:
    def setup_method(self):
        self.tracker = CostTracker()

    def test_record_cost(self):
        record = self.tracker.record(
            operation="rca.analyze",
            orchestrator="rca",
            model="deepseek-reasoner",
            prompt_tokens=1500,
            completion_tokens=800,
        )
        assert record.estimated_cost_usd > 0
        assert record.token_usage.total_tokens == 2300
        assert record.orchestrator == "rca"

    def test_total_cost_accumulates(self):
        self.tracker.record("op1", "rca", "deepseek-chat", 1000, 500)
        self.tracker.record("op2", "copilot", "deepseek-chat", 500, 300)
        assert self.tracker.total_cost > 0
        assert self.tracker.total_tokens == 2300

    def test_by_orchestrator_breakdown(self):
        self.tracker.record("op1", "rca", "deepseek-chat", 1000, 0)
        self.tracker.record("op2", "copilot", "deepseek-chat", 1000, 0)
        breakdown = self.tracker.by_orchestrator()
        assert "rca" in breakdown
        assert "copilot" in breakdown

    def test_by_model_breakdown(self):
        self.tracker.record("op1", "rca", "deepseek-chat", 1000, 0)
        self.tracker.record("op2", "rca", "deepseek-reasoner", 1000, 0)
        breakdown = self.tracker.by_model()
        assert "deepseek-chat" in breakdown
        assert "deepseek-reasoner" in breakdown

    def test_budget_tracking(self):
        self.tracker.set_budget(0.001)  # $0.001 budget
        assert self.tracker.is_over_budget is False
        self.tracker.record("op", "rca", "deepseek-reasoner", 50000, 50000)
        assert self.tracker.is_over_budget is True

    def test_reset_clears_all(self):
        self.tracker.record("op", "rca", "deepseek-chat", 1000, 0)
        self.tracker.reset()
        assert self.tracker.total_cost == 0.0
        assert self.tracker.total_tokens == 0
        assert self.tracker.is_over_budget is False


class TestConfidencePolicy:
    def test_defaults(self):
        policy = ConfidencePolicy()
        assert policy.require_human_review_below == 0.7
        assert policy.reject_below == 0.3
        assert policy.auto_approve_above == 0.9

    def test_custom_thresholds(self):
        policy = ConfidencePolicy(
            require_human_review_below=0.8,
            reject_below=0.2,
            auto_approve_above=0.95,
        )
        assert policy.require_human_review_below == 0.8
        assert policy.reject_below == 0.2
        assert policy.auto_approve_above == 0.95


class TestGovernanceConfig:
    def test_default_config(self):
        config = GovernanceConfig()
        assert config.confidence.require_human_review_below == 0.7
        assert config.max_prompt_length == 4000
        assert config.require_citations is True
        assert config.blocked_intents == []

    def test_get_governance_config(self):
        config = get_governance_config()
        assert isinstance(config, GovernanceConfig)
        assert config.audit.log_all_orchestrator_runs is True

    def test_get_cost_tracker_singleton(self):
        tracker1 = get_cost_tracker()
        tracker2 = get_cost_tracker()
        assert tracker1 is tracker2
