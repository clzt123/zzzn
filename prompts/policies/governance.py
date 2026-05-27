"""prompts/policies/governance.py — AI governance: cost tracking, confidence thresholds, audit policy"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Literal

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Cost governance
# ---------------------------------------------------------------------------


class TokenUsage(BaseModel):
    """Token usage record for a single LLM call."""

    model: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class CostRecord(BaseModel):
    """Cost record for an AI operation."""

    operation: str
    orchestrator: str
    model: str
    token_usage: TokenUsage
    estimated_cost_usd: float = 0.0
    timestamp: float = Field(default_factory=time.time)


# Approximate cost per 1K tokens (USD), updated 2026-Q2
_MODEL_COST_PER_1K: dict[str, tuple[float, float]] = {
    "deepseek-chat": (0.00014, 0.00028),  # (input, output)
    "deepseek-reasoner": (0.00055, 0.00219),  # reasoning models cost more
}


class CostTracker:
    """Track and aggregate AI operation costs."""

    def __init__(self):
        self._records: list[CostRecord] = []
        self._budget_limit_usd: float | None = None

    def set_budget(self, limit_usd: float) -> None:
        self._budget_limit_usd = limit_usd

    def record(
        self,
        operation: str,
        orchestrator: str,
        model: str,
        prompt_tokens: int,
        completion_tokens: int,
    ) -> CostRecord:
        """Record a token usage event and return the cost record."""
        input_price, output_price = _MODEL_COST_PER_1K.get(model, (0.00014, 0.00028))
        estimated_cost = (prompt_tokens / 1000) * input_price + (completion_tokens / 1000) * output_price

        record = CostRecord(
            operation=operation,
            orchestrator=orchestrator,
            model=model,
            token_usage=TokenUsage(
                model=model,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=prompt_tokens + completion_tokens,
            ),
            estimated_cost_usd=round(estimated_cost, 6),
        )
        self._records.append(record)
        return record

    @property
    def total_cost(self) -> float:
        return sum(r.estimated_cost_usd for r in self._records)

    @property
    def total_tokens(self) -> int:
        return sum(r.token_usage.total_tokens for r in self._records)

    @property
    def is_over_budget(self) -> bool:
        if self._budget_limit_usd is None:
            return False
        return self.total_cost > self._budget_limit_usd

    def by_orchestrator(self) -> dict[str, float]:
        """Breakdown of costs by orchestrator."""
        result: dict[str, float] = {}
        for r in self._records:
            result[r.orchestrator] = result.get(r.orchestrator, 0.0) + r.estimated_cost_usd
        return result

    def by_model(self) -> dict[str, float]:
        """Breakdown of costs by model."""
        result: dict[str, float] = {}
        for r in self._records:
            result[r.model] = result.get(r.model, 0.0) + r.estimated_cost_usd
        return result

    def reset(self) -> None:
        self._records.clear()
        self._budget_limit_usd = None


# ---------------------------------------------------------------------------
# Confidence governance
# ---------------------------------------------------------------------------


class ConfidencePolicy(BaseModel):
    """Policy for AI output confidence thresholds."""

    require_human_review_below: float = Field(default=0.7, ge=0.0, le=1.0)
    reject_below: float = Field(default=0.3, ge=0.0, le=1.0)
    auto_approve_above: float = Field(default=0.9, ge=0.0, le=1.0)


# ---------------------------------------------------------------------------
# Audit policy
# ---------------------------------------------------------------------------


class AuditPolicy(BaseModel):
    """Policy for AI operation auditing."""

    log_all_orchestrator_runs: bool = True
    log_tool_executions: bool = True
    log_prompt_versions: bool = True
    retention_days: int = Field(default=365, ge=30, le=2555)
    sample_rate: float = Field(default=1.0, ge=0.0, le=1.0)


# ---------------------------------------------------------------------------
# Governance config
# ---------------------------------------------------------------------------


class GovernanceConfig(BaseModel):
    """Aggregate AI governance configuration."""

    confidence: ConfidencePolicy = Field(default_factory=ConfidencePolicy)
    audit: AuditPolicy = Field(default_factory=AuditPolicy)
    max_prompt_length: int = 4000
    max_output_length: int = 8000
    require_citations: bool = True
    min_citation_count: int = 1
    blocked_intents: list[str] = Field(default_factory=list)


_default_config = GovernanceConfig()
_cost_tracker = CostTracker()


def get_governance_config() -> GovernanceConfig:
    return _default_config


def get_cost_tracker() -> CostTracker:
    return _cost_tracker
