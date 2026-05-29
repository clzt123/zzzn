"""strategy/engine â?singleton autonomous strategy engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

from operations.optimization.strategy.schemas import (
    AdaptiveScalingStrategy,
    AutonomousStrategyReport,
    DynamicDegradationPlan,
    LongHorizonReliabilityPlan,
    OperationalPostureOptimization,
    RecoveryStrategyOptimization,
    StrategyRecommendation,
    VendorStrategySimulation,
)
from operations.optimization.strategy.scaling_strategist import AdaptiveScalingStrategist
from operations.optimization.strategy.degradation_planner import DynamicDegradationPlanner
from operations.optimization.strategy.recovery_optimizer import RecoveryStrategyOptimizer
from operations.optimization.strategy.vendor_simulator import VendorStrategySimulator
from operations.optimization.strategy.posture_optimizer import OperationalPostureOptimizer
from operations.optimization.strategy.horizon_planner import LongHorizonReliabilityPlanner

PREFIX = "STR"


class AutonomousStrategyEngine:
    """Singleton engine composing all autonomous strategy analyzers and producing a unified report."""

    _instance: AutonomousStrategyEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.scaling_strategist = AdaptiveScalingStrategist()
        self.degradation_planner = DynamicDegradationPlanner()
        self.recovery_optimizer = RecoveryStrategyOptimizer()
        self.vendor_simulator = VendorStrategySimulator()
        self.posture_optimizer = OperationalPostureOptimizer()
        self.horizon_planner = LongHorizonReliabilityPlanner()

    @classmethod
    def get_instance(cls) -> AutonomousStrategyEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict | None = None) -> AutonomousStrategyReport:
        data = data or {}

        all_scaling: list[AdaptiveScalingStrategy] = []
        all_degradation: list[DynamicDegradationPlan] = []
        all_recovery: list[RecoveryStrategyOptimization] = []
        all_vendor: list[VendorStrategySimulation] = []
        all_posture: list[OperationalPostureOptimization] = []
        all_horizon: list[LongHorizonReliabilityPlan] = []
        all_recommendations: list[StrategyRecommendation] = []

        # 1. Adaptive Scaling
        scaling_data = data.get("scaling_data", {})
        if scaling_data:
            s_result = self.scaling_strategist.analyze(scaling_data)
            schema = self.scaling_strategist.to_schema(s_result)
            all_scaling.append(schema)
            if schema.scaling_direction != "hold":
                all_recommendations.append(StrategyRecommendation(
                    recommendation_id=f"STR-REC-{uuid.uuid4().hex[:8]}",
                    strategy_type="scaling",
                    title=f"Scale {schema.scaling_direction} {schema.target_component}",
                    description=f"{schema.target_component}: {schema.current_scale} â?{schema.recommended_scale}",
                    expected_impact=schema.confidence,
                    urgency="high" if schema.scaling_direction == "up" else "low",
                ))

        # 2. Degradation Planning
        degradation_data = data.get("degradation_data", {})
        if degradation_data:
            d_result = self.degradation_planner.plan(degradation_data)
            all_degradation.append(self.degradation_planner.to_schema(d_result))

        # 3. Recovery Optimization
        recovery_data = data.get("recovery_data", {})
        if recovery_data:
            r_result = self.recovery_optimizer.optimize(recovery_data)
            all_recovery.append(self.recovery_optimizer.to_schema(r_result))

        # 4. Vendor Simulation
        vendor_data = data.get("vendor_data", {})
        if vendor_data:
            v_result = self.vendor_simulator.simulate(vendor_data)
            all_vendor.append(self.vendor_simulator.to_schema(v_result))

        # 5. Posture Optimization
        posture_data = data.get("posture_data", {})
        if posture_data:
            p_result = self.posture_optimizer.optimize(posture_data)
            all_posture.append(self.posture_optimizer.to_schema(p_result))

        # 6. Long-Horizon Planning
        horizon_data = data.get("horizon_data", {})
        if horizon_data:
            h_result = self.horizon_planner.plan(horizon_data)
            all_horizon.append(self.horizon_planner.to_schema(h_result))

        # Compute overall score
        scores: list[float] = []
        if all_scaling:
            scores.append(all_scaling[0].confidence)
        if all_recovery:
            scores.append(all_recovery[0].improvement_pct)
        if all_horizon:
            scores.append(all_horizon[0].projected_reliability)
        overall = sum(scores) / len(scores) if scores else 50.0

        # Summary
        summary_parts: list[str] = []
        if all_scaling:
            ss = all_scaling[0]
            summary_parts.append(f"Scaling: {ss.scaling_direction} {ss.target_component} ({ss.current_scale}→{ss.recommended_scale})")
        if all_degradation:
            summary_parts.append(f"Degradation plan: {len(all_degradation[0].degradation_levels)} levels")
        if all_recovery:
            summary_parts.append(f"Recovery: {all_recovery[0].optimized_strategy} (+{all_recovery[0].improvement_pct:.1f}%)")
        if all_vendor:
            summary_parts.append(f"Vendor: {all_vendor[0].recommended_vendor} recommended")
        if all_horizon:
            summary_parts.append(f"Horizon: {all_horizon[0].projected_reliability}% in {all_horizon[0].horizon_months}mo")

        summary = "; ".join(summary_parts) if summary_parts else "No data available"

        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return AutonomousStrategyReport(
            report_id=report_id,
            scaling_strategies=all_scaling,
            degradation_plans=all_degradation,
            recovery_optimizations=all_recovery,
            vendor_simulations=all_vendor,
            posture_optimizations=all_posture,
            horizon_plans=all_horizon,
            recommendations=all_recommendations,
            summary=summary,
            overall_strategy_score=round(overall, 2),
        )
