"""strategy/schemas — typed schemas for autonomous strategy engine"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class AdaptiveScalingStrategy(BaseModel):
    """Adaptive scaling strategy for dynamic resource management."""

    strategy_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    target_component: str = ""
    current_scale: int = 1
    recommended_scale: int = 1
    scaling_direction: Literal["up", "down", "hold"] = "hold"
    confidence: float = Field(default=50.0, ge=0.0, le=100.0)
    reasoning: str = ""


class DynamicDegradationPlan(BaseModel):
    """Dynamic degradation plan for graceful service degradation."""

    plan_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    service_id: str = ""
    degradation_levels: list[dict] = Field(default_factory=list)
    current_level: int = 0
    trigger_conditions: list[str] = Field(default_factory=list)
    rollback_criteria: list[str] = Field(default_factory=list)


class RecoveryStrategyOptimization(BaseModel):
    """Recovery strategy optimization analysis."""

    optimization_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    current_strategy: str = ""
    optimized_strategy: str = ""
    improvement_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    cost_savings: float = 0.0
    risk_reduction_pct: float = Field(default=0.0, ge=0.0, le=100.0)


class VendorStrategySimulation(BaseModel):
    """Vendor strategy simulation for multi-vendor scenarios."""

    simulation_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    vendors_evaluated: int = 0
    recommended_vendor: str = ""
    cost_comparison: dict[str, float] = Field(default_factory=dict)
    risk_assessment: dict[str, float] = Field(default_factory=dict)
    strategy_rankings: list[dict] = Field(default_factory=list)


class OperationalPostureOptimization(BaseModel):
    """Operational posture optimization recommendation."""

    optimization_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    current_posture: str = ""
    recommended_posture: str = ""
    optimization_gain_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    implementation_effort: Literal["low", "medium", "high"] = "medium"
    affected_services: list[str] = Field(default_factory=list)


class LongHorizonReliabilityPlan(BaseModel):
    """Long-horizon reliability planning projection."""

    plan_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    horizon_months: int = 12
    target_reliability: float = Field(default=99.9, ge=0.0, le=100.0)
    projected_reliability: float = Field(default=99.9, ge=0.0, le=100.0)
    investment_required: float = 0.0
    milestones: list[dict] = Field(default_factory=list)


class StrategyRecommendation(BaseModel):
    """Individual strategy recommendation."""

    recommendation_id: str
    __version__: str = "1.0.0"

    strategy_type: Literal["scaling", "degradation", "recovery", "vendor", "posture", "horizon"] = "scaling"
    title: str = ""
    description: str = ""
    expected_impact: float = Field(default=0.0, ge=0.0, le=100.0)
    urgency: Literal["low", "medium", "high", "critical"] = "medium"
    approval_required: bool = True


class AutonomousStrategyReport(BaseModel):
    """Complete autonomous strategy report."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    scaling_strategies: list[AdaptiveScalingStrategy] = Field(default_factory=list)
    degradation_plans: list[DynamicDegradationPlan] = Field(default_factory=list)
    recovery_optimizations: list[RecoveryStrategyOptimization] = Field(default_factory=list)
    vendor_simulations: list[VendorStrategySimulation] = Field(default_factory=list)
    posture_optimizations: list[OperationalPostureOptimization] = Field(default_factory=list)
    horizon_plans: list[LongHorizonReliabilityPlan] = Field(default_factory=list)
    recommendations: list[StrategyRecommendation] = Field(default_factory=list)
    summary: str = ""
    overall_strategy_score: float = Field(default=50.0, ge=0.0, le=100.0)
