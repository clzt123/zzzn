"""infrastructure/brain/engine.py — InfrastructureBrainEngine (singleton)"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime
from typing import Any

from infrastructure.brain.schemas import (
    AIAwareBalancing,
    AutonomousTopologyAdaptation,
    GlobalWorkloadCognition,
    InfrastructureBrainReport,
    InfrastructureCognition,
    InfrastructureRiskForecast,
    PredictiveCapacityForecast,
    RegionalResilienceOrchestration,
)
from infrastructure.brain.infrastructure_cognition import InfrastructureCognitionAnalyzer
from infrastructure.brain.capacity_forecaster import PredictiveCapacityForecaster
from infrastructure.brain.workload_cognition import GlobalWorkloadCognitionAnalyzer
from infrastructure.brain.ai_balancer import AIAwareInfrastructureBalancer
from infrastructure.brain.topology_adapter import AutonomousTopologyAdapter
from infrastructure.brain.resilience_orchestrator import RegionalResilienceOrchestrator
from infrastructure.brain.risk_forecaster import InfrastructureRiskForecaster

PREFIX = "IB"


class InfrastructureBrainEngine:
    """Singleton engine that orchestrates all infrastructure brain analysis components."""

    _instance: InfrastructureBrainEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self._cognition_analyzer = InfrastructureCognitionAnalyzer()
        self._capacity_forecaster = PredictiveCapacityForecaster()
        self._workload_analyzer = GlobalWorkloadCognitionAnalyzer()
        self._ai_balancer = AIAwareInfrastructureBalancer()
        self._topology_adapter = AutonomousTopologyAdapter()
        self._resilience_orchestrator = RegionalResilienceOrchestrator()
        self._risk_forecaster = InfrastructureRiskForecaster()

    @classmethod
    def get_instance(cls) -> InfrastructureBrainEngine:
        """Return the singleton instance, creating it if needed (double-checked locking)."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """Reset the singleton instance (for testing)."""
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict[str, Any] | None = None) -> InfrastructureBrainReport:
        """Run the full infrastructure brain assessment and return a composite report."""
        if data is None:
            data = {}

        cognition_data = data.get("cognition_data", {})
        capacity_data = data.get("capacity_data", {})
        workload_data = data.get("workload_data", {})
        balancer_data = data.get("balancer_data", {})
        topology_data = data.get("topology_data", {})
        resilience_data = data.get("resilience_data", {})
        risk_data = data.get("risk_data", {})

        cognition_result = self._cognition_analyzer.cognize(cognition_data)
        cognition = self._cognition_analyzer.to_schema(cognition_result)

        capacity_result = self._capacity_forecaster.forecast(capacity_data)
        capacity_forecast = self._capacity_forecaster.to_schema(capacity_result)

        workload_result = self._workload_analyzer.analyze(workload_data)
        workload_cognition = self._workload_analyzer.to_schema(workload_result)

        balancer_result = self._ai_balancer.balance(balancer_data)
        ai_balancing = self._ai_balancer.to_schema(balancer_result)

        topology_result = self._topology_adapter.adapt(topology_data)
        topology_adaptation = self._topology_adapter.to_schema(topology_result)

        resilience_result = self._resilience_orchestrator.orchestrate(resilience_data)
        resilience_orchestration = self._resilience_orchestrator.to_schema(resilience_result)

        risk_result = self._risk_forecaster.forecast(risk_data)
        risk_forecast = self._risk_forecaster.to_schema(risk_result)

        overall_score = self._compute_overall_score(cognition, capacity_forecast, workload_cognition,
                                                      ai_balancing, topology_adaptation,
                                                      resilience_orchestration, risk_forecast)

        summary, recommendations, critical_alerts = self._build_summary(
            cognition, capacity_forecast, workload_cognition,
            ai_balancing, topology_adaptation, resilience_orchestration, risk_forecast
        )

        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return InfrastructureBrainReport(
            report_id=report_id,
            timestamp=datetime.utcnow(),
            cognition=cognition,
            capacity_forecast=capacity_forecast,
            workload_cognition=workload_cognition,
            ai_balancing=ai_balancing,
            topology_adaptation=topology_adaptation,
            resilience_orchestration=resilience_orchestration,
            risk_forecast=risk_forecast,
            overall_score=round(overall_score, 2),
            summary=summary,
            recommendations=recommendations,
            critical_alerts=critical_alerts,
        )

    def _compute_overall_score(
        self,
        cognition: InfrastructureCognition,
        capacity: PredictiveCapacityForecast,
        workload: GlobalWorkloadCognition,
        balancing: AIAwareBalancing,
        topology: AutonomousTopologyAdaptation,
        resilience: RegionalResilienceOrchestration,
        risk: InfrastructureRiskForecast,
    ) -> float:
        """Compute a weighted overall score from all assessment components."""
        scores: list[float] = []

        scores.append(cognition.overall_health_score * 0.20)
        scores.append(max(0.0, 100.0 - (capacity.predicted_cpu_demand * 0.15)) * 0.15)
        scores.append(workload.global_health_score * 0.15)
        scores.append(balancing.estimated_impact_score * 0.10)
        scores.append((topology.adaptation_confidence * 0.5 + topology.topology_health_after * 0.5) * 0.15)
        scores.append(resilience.resilience_score * 0.15)
        scores.append((100.0 - risk.security_incident_probability) * 0.10)

        return sum(scores)

    def _build_summary(
        self,
        cognition: InfrastructureCognition,
        capacity: PredictiveCapacityForecast,
        workload: GlobalWorkloadCognition,
        balancing: AIAwareBalancing,
        topology: AutonomousTopologyAdaptation,
        resilience: RegionalResilienceOrchestration,
        risk: InfrastructureRiskForecast,
    ) -> tuple[str, list[str], list[str]]:
        """Build summary text, recommendations, and critical alerts from all components."""
        recommendations: list[str] = []
        critical_alerts: list[str] = []

        # Collect from cognition
        recommendations.extend(cognition.recommendations)
        if cognition.anomalies_detected:
            critical_alerts.extend(cognition.anomalies_detected)

        # Collect from capacity
        recommendations.extend(capacity.scaling_recommendations)

        # Collect from workload
        if workload.bottleneck_regions:
            for region in workload.bottleneck_regions:
                critical_alerts.append(f"Bottleneck detected in region: {region}")

        # Collect from balancing
        recommendations.extend(balancing.rebalance_actions)

        # Collect from topology
        recommendations.extend(topology.rollback_plan[:1])  # readiness note
        if topology.nodes_to_remove > 0:
            critical_alerts.append(f"Planning to remove {topology.nodes_to_remove} node(s) from topology")

        # Collect from resilience
        recommendations.extend(resilience.recommended_improvements)
        if resilience.vulnerable_regions:
            for region in resilience.vulnerable_regions:
                critical_alerts.append(f"Vulnerable region: {region}")

        # Collect from risk
        recommendations.extend(risk.mitigation_actions)
        if risk.overall_risk_level in ("high", "critical"):
            critical_alerts.append(f"Overall risk level is {risk.overall_risk_level.upper()}")

        summary_parts = []
        if cognition.anomalies_detected:
            summary_parts.append(f"{len(cognition.anomalies_detected)} infrastructure anomaly(ies) detected")
        if capacity.scaling_recommendations:
            summary_parts.append(f"{len(capacity.scaling_recommendations)} scaling recommendation(s)")
        if workload.bottleneck_regions:
            summary_parts.append(f"{len(workload.bottleneck_regions)} bottleneck region(s)")
        summary_parts.append(f"Overall risk level: {risk.overall_risk_level}")

        summary = "; ".join(summary_parts) if summary_parts else "No significant issues detected"

        return summary, recommendations, critical_alerts
