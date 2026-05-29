"""evaluation/quality_gates/schemas.py — typed Pydantic schemas for quality gates"""
from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field

__version__ = "1.0.0"


class GateName(StrEnum):
    """Standardized gate identifiers."""
    HALLUCINATION_RATE = "hallucination_rate"
    CITATION_VERIFICATION_RATE = "citation_verification_rate"
    REGRESSION_SCORE = "regression_score"
    SYNTHETIC_ROBUSTNESS_SCORE = "synthetic_robustness_score"
    TENANT_ISOLATION_VERIFICATION = "tenant_isolation_verification"


class GateComparison(StrEnum):
    LT = "lt"
    GT = "gt"
    LTE = "lte"
    GTE = "gte"


class GateThresholds(BaseModel):
    """Configurable thresholds for a single quality gate."""
    gate_name: str = Field(..., description="e.g. 'hallucination_rate'")
    warning: float = Field(..., description="Emit warning when value crosses this threshold")
    critical: float = Field(..., description="Block pipeline when value crosses this threshold")
    comparison: GateComparison = Field(
        ..., description="How to compare measured value vs threshold (lt/gt/lte/gte)"
    )
    unit: str = Field(default="", description="Unit label for display")

    def evaluate(self, value: float) -> Literal["pass", "warn", "fail"]:
        """Evaluate a measured value against these thresholds.

        LT:  value <  critical → fail, value <  warning → warn, else pass (strict)
        LTE: value <= critical → fail, value <= warning → warn, else pass (inclusive)
        GT:  value >  critical → fail, value >  warning → warn, else pass (strict)
        GTE: value >= critical → fail, value >= warning → warn, else pass (inclusive)
        """
        if self.comparison == GateComparison.LT:
            if value < self.critical:
                return "fail"
            if value < self.warning:
                return "warn"
            return "pass"
        elif self.comparison == GateComparison.LTE:
            if value <= self.critical:
                return "fail"
            if value <= self.warning:
                return "warn"
            return "pass"
        elif self.comparison == GateComparison.GT:
            if value > self.critical:
                return "fail"
            if value > self.warning:
                return "warn"
            return "pass"
        else:  # GTE
            if value >= self.critical:
                return "fail"
            if value >= self.warning:
                return "warn"
            return "pass"


class QualityGateResult(BaseModel):
    """Single quality gate evaluation result."""
    gate_name: str
    value: float = Field(..., description="Actual measured value")
    threshold: GateThresholds = Field(..., description="Thresholds used for evaluation")
    status: Literal["pass", "warn", "fail"] = Field(..., description="Evaluation result")
    message: str = Field(default="", description="Human-readable explanation")
    metadata: dict = Field(
        default_factory=dict, description="Additional context (case breakdown, etc.)"
    )


class QualityGateReport(BaseModel):
    """Aggregate report of all quality gate evaluations."""
    report_id: str
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    __version__: str = "1.0.0"
    benchmark_report_id: str | None = Field(default=None)
    environment: Literal["staging", "production"] = "staging"
    gates: list[QualityGateResult] = Field(default_factory=list)
    overall_status: Literal["pass", "warn", "fail"] = "pass"
    summary: str = ""


class EnvironmentThresholds(BaseModel):
    """Preset thresholds for all gates per environment."""
    environment: Literal["staging", "production"]
    hallucination_rate: GateThresholds
    citation_verification_rate: GateThresholds
    regression_score: GateThresholds
    synthetic_robustness_score: GateThresholds
    tenant_isolation_verification: GateThresholds
