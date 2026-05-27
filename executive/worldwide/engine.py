"""executive/worldwide/engine — singleton global executive engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

from executive.worldwide.schemas import (
    CascadingRiskForecast,
    FederationStabilityMap,
    GlobalAIGovernancePosture,
    GlobalExecutiveReport,
    GlobalOperationsPosture,
    RegionalCostEfficiency,
    RegionHealthRanking,
    WorldwideIncidentMap,
)
from executive.worldwide.posture import GlobalPostureAggregator
from executive.worldwide.region_ranking import RegionHealthRanker
from executive.worldwide.stability_map import FederationStabilityMapper
from executive.worldwide.ai_governance import GlobalAIGovernancePostureAnalyzer
from executive.worldwide.cost_efficiency import RegionalCostEfficiencyAnalyzer
from executive.worldwide.incident_map import WorldwideIncidentMapper
from executive.worldwide.risk_forecast import CascadingRiskForecaster


PREFIX = "GE"


class GlobalExecutiveEngine:
    """Singleton engine composing all global executive analyzers and producing a unified report."""

    _instance: GlobalExecutiveEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.posture_agg = GlobalPostureAggregator()
        self.ranker = RegionHealthRanker()
        self.stability_mapper = FederationStabilityMapper()
        self.governance_analyzer = GlobalAIGovernancePostureAnalyzer()
        self.cost_analyzer = RegionalCostEfficiencyAnalyzer()
        self.incident_mapper = WorldwideIncidentMapper()
        self.risk_forecaster = CascadingRiskForecaster()

    @classmethod
    def get_instance(cls) -> GlobalExecutiveEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict | None = None) -> GlobalExecutiveReport:
        data = data or {}

        # 1. Global Operations Posture
        region_health = data.get("region_health", {})
        posture = self.posture_agg.assess(region_health)

        # 2. Region Health Rankings
        region_scores = data.get("region_scores", {})
        uptimes = data.get("uptimes", {})
        region_incidents = data.get("region_incidents", {})
        rankings = self.ranker.rank(region_scores, uptimes, region_incidents)

        # 3. Federation Stability Map
        region_stabilities = data.get("region_stabilities", {})
        dependencies = data.get("dependencies", {})
        stability_map = self.stability_mapper.map_stability(region_stabilities, dependencies)

        # 4. AI Governance Posture
        region_compliance = data.get("region_compliance", {})
        violations = data.get("violations", 0)
        drifts = data.get("drifts", 0)
        governance = self.governance_analyzer.analyze(region_compliance, violations, drifts)

        # 5. Regional Cost Efficiencies
        cost_efficiencies: list[RegionalCostEfficiency] = []
        for entry in data.get("cost_data", []):
            efficiency = self.cost_analyzer.analyze(
                region_id=entry.get("region_id", "unknown"),
                monthly_cost=entry.get("monthly_cost", 0.0),
                request_count=entry.get("request_count", 0),
                waste_pct=entry.get("waste_pct", 0.0),
            )
            cost_efficiencies.append(efficiency)

        # 6. Worldwide Incident Map
        incidents_by_region = data.get("incidents_by_region", {})
        severity_breakdown = data.get("severity_breakdown", {})
        incident_map = self.incident_mapper.map_incidents(incidents_by_region, severity_breakdown)

        # 7. Cascading Risk Forecast
        risk_sources = data.get("risk_sources", [])
        risk_forecast = self.risk_forecaster.forecast(risk_sources, dependencies)

        # Compute overall grade
        overall_grade = self._compute_grade(
            posture=posture,
            stability_map=stability_map,
            governance=governance,
            incident_map=incident_map,
            risk_forecast=risk_forecast,
        )

        # Build summary
        summary_parts: list[str] = []
        if posture.overall_status != "unknown":
            summary_parts.append(
                f"Global posture: {posture.overall_status}"
                f" ({posture.regions_healthy}/{posture.total_regions} regions healthy)"
            )
        if rankings:
            top_region = rankings[0]
            summary_parts.append(
                f"Top region: {top_region.region_id} (score {top_region.health_score:.1f})"
            )
        if incident_map.total_active_incidents > 0:
            summary_parts.append(
                f"Active incidents: {incident_map.total_active_incidents}"
                f" ({incident_map.global_severity})"
            )
        if risk_forecast.risk_score > 0:
            summary_parts.append(
                f"Risk score: {risk_forecast.risk_score:.1f}/100"
            )

        summary = "; ".join(summary_parts) if summary_parts else "No data available"

        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return GlobalExecutiveReport(
            report_id=report_id,
            posture=posture,
            region_rankings=rankings,
            stability_map=stability_map,
            ai_governance=governance,
            cost_efficiencies=cost_efficiencies,
            incident_map=incident_map,
            risk_forecast=risk_forecast,
            summary=summary,
            overall_grade=overall_grade,
        )

    def _compute_grade(
        self,
        posture: GlobalOperationsPosture,
        stability_map: FederationStabilityMap,
        governance: GlobalAIGovernancePosture,
        incident_map: WorldwideIncidentMap,
        risk_forecast: CascadingRiskForecast,
    ) -> str:
        """Compute an overall letter grade from all panels."""
        score = 100.0

        # Posture penalties
        if posture.overall_status == "critical":
            score -= 30
        elif posture.overall_status == "degraded":
            score -= 15

        # Stability penalties
        if stability_map.stability_score < 60:
            score -= 20
        elif stability_map.stability_score < 80:
            score -= 10

        # Governance penalties
        if governance.overall_compliance_pct < 80:
            score -= 15
        elif governance.overall_compliance_pct < 90:
            score -= 5

        # Incident penalties
        if incident_map.global_severity == "critical":
            score -= 25
        elif incident_map.global_severity == "high":
            score -= 15
        elif incident_map.global_severity == "medium":
            score -= 5

        # Risk forecast penalties
        if risk_forecast.risk_score > 60:
            score -= 10

        score = max(0.0, min(100.0, score))

        if score >= 90:
            return "A"
        elif score >= 75:
            return "B"
        elif score >= 50:
            return "C"
        elif score >= 30:
            return "D"
        else:
            return "F"
