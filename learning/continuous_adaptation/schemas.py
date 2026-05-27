from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class OnlineLearningGovernance(BaseModel):
    """Schema for online learning governance."""

    __version__: str = "1.0.0"

    learning_id: str
    policy_bounds: list[str] = Field(default_factory=list)
    learning_rate: float = Field(ge=0, le=1)
    adaptation_approvals: int = Field(ge=0)
    bounded_adaptation: bool = False


class AdaptivePromptEvolution(BaseModel):
    """Schema for adaptive prompt evolution."""

    __version__: str = "1.0.0"

    evolution_id: str
    prompt_versions: list[str] = Field(default_factory=list)
    evolution_fitness: float = Field(ge=0, le=1)
    prompt_hash_chain: str = ""
    stability_preserved: bool = True


class RCAOutcomeReinforcement(BaseModel):
    """Schema for RCA outcome reinforcement."""

    __version__: str = "1.0.0"

    reinforcement_id: str
    rca_patterns: list[str] = Field(default_factory=list)
    reinforcement_score: float = Field(ge=0, le=1)
    outcome_verified: bool = False
    learning_retention: float = Field(ge=0, le=1)


class PolicyFeedbackOptimization(BaseModel):
    """Schema for policy feedback optimization."""

    __version__: str = "1.0.0"

    optimization_id: str
    feedback_cycles: int = Field(ge=0)
    optimization_gain: float = Field(ge=0, le=1)
    policy_drift_detected: bool = False
    feedback_hash: str = ""


class OperatorCorrectionIngestion(BaseModel):
    """Schema for operator correction ingestion."""

    __version__: str = "1.0.0"

    correction_id: str
    corrections_ingested: int = Field(ge=0)
    correction_acceptance_rate: float = Field(ge=0, le=1)
    labeled_corrections: list[str] = Field(default_factory=list)
    correction_lineage_hash: str = ""


class StrategyConvergenceLearning(BaseModel):
    """Schema for strategy convergence learning."""

    __version__: str = "1.0.0"

    convergence_id: str
    strategy_iterations: int = Field(ge=0)
    convergence_score: float = Field(ge=0, le=1)
    convergence_stability: float = Field(ge=0, le=1)
    strategies_evaluated: list[str] = Field(default_factory=list)


class BoundedAutonomousAdaptation(BaseModel):
    """Schema for bounded autonomous adaptation."""

    __version__: str = "1.0.0"

    adaptation_id: str
    autonomy_bounds: list[str] = Field(default_factory=list)
    adaptation_safety_score: float = Field(ge=0, le=1)
    override_triggers: int = Field(ge=0)
    is_bounded: bool = True
    rollback_count: int = Field(default=0, ge=0)


class ContinuousAdaptationReport(BaseModel):
    """Schema for continuous adaptation report."""

    __version__: str = "1.0.0"

    report_id: str
    generated_at: datetime
    online_learning_governance: Optional[OnlineLearningGovernance] = None
    adaptive_prompt_evolution: Optional[AdaptivePromptEvolution] = None
    rca_outcome_reinforcement: Optional[RCAOutcomeReinforcement] = None
    policy_feedback_optimization: Optional[PolicyFeedbackOptimization] = None
    operator_correction_ingestion: Optional[OperatorCorrectionIngestion] = None
    strategy_convergence_learning: Optional[StrategyConvergenceLearning] = None
    bounded_autonomous_adaptation: Optional[BoundedAutonomousAdaptation] = None
    overall_adaptation_score: float = Field(default=0.0, ge=0, le=1)
    summary: str = ""
