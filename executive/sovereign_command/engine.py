"""executive/sovereign_command/engine — singleton worldwide sovereign command engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

from executive.sovereign_command.schemas import (
    AISovereigntyScore,
    AutonomousReadinessTrajectory,
    EnterpriseNeuralIntelligenceMap,
    GlobalGovernanceHeatmap,
    InfrastructureResilienceIndex,
    SovereignCommandReport,
    SovereignOperationalPosture,
    SystemicRiskForecast,
    WorldwideCognitiveStability,
)
from executive.sovereign_command.posture_analyzer import SovereignOperationalPostureAnalyzer
from executive.sovereign_command.governance_heatmap import GlobalGovernanceHeatmapAnalyzer
from executive.sovereign_command.sovereignty_scorer import AISovereigntyScorer
from executive.sovereign_command.cognitive_stability import WorldwideCognitiveStabilityAnalyzer
from executive.sovereign_command.neural_intel_map import EnterpriseNeuralIntelligenceMapper
from executive.sovereign_command.systemic_risk_forecaster import SystemicRiskForecaster
from executive.sovereign_command.infrastructure_resilience import InfrastructureResilienceAnalyzer
from executive.sovereign_command.readiness_trajectory import AutonomousReadinessTrajectoryProjector

PREFIX = "ESC"


class SovereignCommandEngine:
    """Singleton worldwide sovereign command center engine composing all executive analyzers."""

    _instance: SovereignCommandEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.posture_analyzer = SovereignOperationalPostureAnalyzer()
        self.heatmap_analyzer = GlobalGovernanceHeatmapAnalyzer()
        self.sovereignty_scorer = AISovereigntyScorer()
        self.cognitive_stability = WorldwideCognitiveStabilityAnalyzer()
        self.neural_mapper = EnterpriseNeuralIntelligenceMapper()
        self.risk_forecaster = SystemicRiskForecaster()
        self.resilience_analyzer = InfrastructureResilienceAnalyzer()
        self.trajectory_projector = AutonomousReadinessTrajectoryProjector()

    @classmethod
    def get_instance(cls) -> SovereignCommandEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict | None = None) -> SovereignCommandReport:
        data = data or {}

        posture: SovereignOperationalPosture | None = None
        posture_data = data.get("posture_data", {})
        if posture_data:
            p_result = self.posture_analyzer.analyze(posture_data)
            posture = self.posture_analyzer.to_schema(p_result)

        heatmap: GlobalGovernanceHeatmap | None = None
        heatmap_data = data.get("heatmap_data", {})
        if heatmap_data:
            h_result = self.heatmap_analyzer.analyze(heatmap_data)
            heatmap = self.heatmap_analyzer.to_schema(h_result)

        sovereignty: AISovereigntyScore | None = None
        sov_data = data.get("sovereignty_data", {})
        if sov_data:
            s_result = self.sovereignty_scorer.score(sov_data)
            sovereignty = self.sovereignty_scorer.to_schema(s_result)

        stability: WorldwideCognitiveStability | None = None
        stability_data = data.get("stability_data", {})
        if stability_data:
            st_result = self.cognitive_stability.analyze(stability_data)
            stability = self.cognitive_stability.to_schema(st_result)

        neural_map: EnterpriseNeuralIntelligenceMap | None = None
        neural_data = data.get("neural_data", {})
        if neural_data:
            n_result = self.neural_mapper.map(neural_data)
            neural_map = self.neural_mapper.to_schema(n_result)

        risk_forecast: SystemicRiskForecast | None = None
        risk_data = data.get("risk_data", {})
        if risk_data:
            r_result = self.risk_forecaster.forecast(risk_data)
            risk_forecast = self.risk_forecaster.to_schema(r_result)

        resilience: InfrastructureResilienceIndex | None = None
        resilience_data = data.get("resilience_data", {})
        if resilience_data:
            res_result = self.resilience_analyzer.analyze(resilience_data)
            resilience = self.resilience_analyzer.to_schema(res_result)

        trajectory: AutonomousReadinessTrajectory | None = None
        trajectory_data = data.get("trajectory_data", {})
        if trajectory_data:
            t_result = self.trajectory_projector.project(trajectory_data)
            trajectory = self.trajectory_projector.to_schema(t_result)

        # Overall sovereign score
        scores: list[float] = []
        if heatmap: scores.append(heatmap.heatmap_score)
        if sovereignty: scores.append(sovereignty.overall_sovereignty_pct)
        if stability: scores.append(stability.stability_index)
        if resilience: scores.append(resilience.overall_resilience_pct)
        overall = sum(scores) / len(scores) if scores else 100.0

        summary_parts: list[str] = []
        if posture: summary_parts.append(f"Posture: {posture.overall_status} ({posture.regions_monitored} regions)")
        if heatmap: summary_parts.append(f"Governance heatmap: {heatmap.heatmap_score:.1f}%")
        if sovereignty: summary_parts.append(f"AI Sovereignty: {sovereignty.overall_sovereignty_pct:.1f}%")
        if stability: summary_parts.append(f"Cognitive stability: {stability.stability_index:.1f}")
        if risk_forecast: summary_parts.append(f"Systemic risk: {risk_forecast.systemic_risk_index:.1f}")
        if resilience: summary_parts.append(f"Resilience: {resilience.overall_resilience_pct:.1f}%")
        if trajectory: summary_parts.append(f"Trajectory: {trajectory.current_readiness_pct:.1f}%")

        summary = "; ".join(summary_parts) if summary_parts else "No sovereign data available"

        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return SovereignCommandReport(
            report_id=report_id,
            operational_posture=posture,
            governance_heatmap=heatmap,
            ai_sovereignty_score=sovereignty,
            cognitive_stability=stability,
            neural_intelligence_map=neural_map,
            systemic_risk_forecast=risk_forecast,
            infrastructure_resilience=resilience,
            autonomous_readiness_trajectory=trajectory,
            overall_sovereign_score=round(overall, 2),
            summary=summary,
        )
