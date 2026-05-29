"""executive/engine â?singleton executive report engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

from operations.executive.schemas import (
    CostEfficiencyTrend,
    ExecutiveReport,
    FactoryRanking,
    PlatformRiskSummary,
    ReliabilityTrend,
    WeeklyExecutiveSummary,
)
from operations.executive.weekly_summary import WeeklySummaryGenerator
from operations.executive.risk_panel import RiskPanelGenerator
from operations.executive.reliability_trend import ReliabilityTrendGenerator
from operations.executive.cost_efficiency import CostEfficiencyAnalyzer
from operations.executive.governance_posture import GovernancePostureScorer
from operations.executive.factory_ranking import FactoryRankingGenerator


class ExecutiveReportEngine:
    """Singleton engine that composes all executive report generators."""

    _instance: ExecutiveReportEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.weekly_generator = WeeklySummaryGenerator()
        self.risk_generator = RiskPanelGenerator()
        self.reliability_generator = ReliabilityTrendGenerator()
        self.cost_analyzer = CostEfficiencyAnalyzer()
        self.governance_scorer = GovernancePostureScorer()
        self.factory_generator = FactoryRankingGenerator()

    @classmethod
    def get_instance(cls) -> ExecutiveReportEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def run(
        self,
        weekly_summary: WeeklyExecutiveSummary | None = None,
        risk_summary: PlatformRiskSummary | None = None,
        reliability_trends: list[ReliabilityTrend] | None = None,
        cost_efficiency: CostEfficiencyTrend | None = None,
        governance_posture: dict | None = None,
        factory_rankings: list[dict] | None = None,
    ) -> ExecutiveReport:
        report_id = f"EXEC-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        # Generate defaults if not provided
        if weekly_summary is None:
            weekly_summary = self.weekly_generator.generate()

        if risk_summary is None:
            risk_summary = self.risk_generator.generate()

        if reliability_trends is None:
            reliability_trends = []

        if cost_efficiency is None:
            cost_efficiency = self.cost_analyzer.analyze(
                period="current_week",
                total_tokens=0,
                total_cost_usd=0.0,
                successful_analyses=0,
            )

        if governance_posture is not None:
            gov = self.governance_scorer.score(**governance_posture)
        else:
            gov = self.governance_scorer.score()

        factory_ranking_list = self.factory_generator.generate(
            factory_rankings or []
        )

        return ExecutiveReport(
            report_id=report_id,
            weekly_summary=weekly_summary,
            risk_summary=risk_summary,
            reliability_trends=reliability_trends,
            cost_efficiency=cost_efficiency,
            governance_posture=gov,
            factory_rankings=factory_ranking_list,
        )
