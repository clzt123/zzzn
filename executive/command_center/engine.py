"""executive/command_center/engine — singleton command center engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime
from typing import Literal

from executive.command_center.schemas import (
    ActiveIncident,
    AIGovernanceHealth,
    CommandCenterReport,
    CostEfficiencyTrend,
    FactoryOperationalRanking,
)
from executive.command_center.posture import PostureAggregator
from executive.command_center.heatmap import HeatmapGenerator
from executive.command_center.scaling_pressure import ScalingPressureCalculator
from executive.command_center.recovery_readiness import RecoveryReadinessCalculator


class CommandCenterEngine:
    """Singleton engine rendering all command center panels."""

    _instance: CommandCenterEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.posture_agg = PostureAggregator()
        self.heatmap_gen = HeatmapGenerator()
        self.pressure_calc = ScalingPressureCalculator()
        self.readiness_calc = RecoveryReadinessCalculator()

    @classmethod
    def get_instance(cls) -> CommandCenterEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def render(self, data: dict | None = None) -> CommandCenterReport:
        data = data or {}

        # Posture
        posture = self.posture_agg.assess(
            active_incidents=data.get("active_incidents", 0),
            services_healthy=data.get("services_healthy", 5),
            services_degraded=data.get("services_degraded", 0),
            services_down=data.get("services_down", 0),
        )

        # Active incidents
        incidents = []
        for inc in data.get("incidents", []):
            incidents.append(ActiveIncident(
                incident_id=inc.get("id", f"INC-{len(incidents)}"),
                title=inc.get("title", ""),
                severity=inc.get("severity", "sev3"),
                state=inc.get("state", "detected"),
            ))

        # Heatmap
        heatmap = self.heatmap_gen.generate(
            services=data.get("reliability_scores", {}),
            zones=data.get("zones", []),
        )

        # Factory rankings
        rankings = []
        for i, factory in enumerate(data.get("factories", [])):
            score = factory.get("score", 50.0)
            if score >= 90:
                status = "excellent"
            elif score >= 75:
                status = "good"
            elif score >= 50:
                status = "fair"
            else:
                status = "poor"
            rankings.append(FactoryOperationalRanking(
                ranking_id=f"rank-{uuid.uuid4().hex[:8]}",
                factory_id=factory.get("id", f"factory-{i}"),
                rank=i + 1,
                score=score,
                status=status,
            ))

        # Governance health
        gov = AIGovernanceHealth(
            health_id=f"gov-{uuid.uuid4().hex[:8]}",
            schema_compliance_pct=data.get("schema_compliance", 100.0),
            cross_layer_violations=data.get("cross_layer_violations", 0),
            observability_gaps=data.get("observability_gaps", 0),
            untyped_payloads=data.get("untyped_payloads", 0),
        )

        # Scaling pressures
        pressures = []
        for svc in data.get("scaling_services", []):
            pressures.append(self.pressure_calc.calculate(
                service=svc.get("name", "unknown"),
                current_load_pct=svc.get("load_pct", 0.0),
                trend_factor=svc.get("trend_factor", 1.0),
            ))

        # Cost trend
        cost = CostEfficiencyTrend(
            trend_id=f"cost-trend-{uuid.uuid4().hex[:8]}",
            current_monthly_cost=data.get("current_monthly_cost", 0.0),
            previous_monthly_cost=data.get("previous_monthly_cost", 0.0),
            trend_pct=data.get("cost_trend_pct", 0.0),
            direction=data.get("cost_direction", "flat"),
        )

        # Recovery readiness
        readiness = self.readiness_calc.calculate(
            backup_health=data.get("backup_health", 70.0),
            rollback_readiness=data.get("rollback_readiness", 80.0),
            failover_tested=data.get("failover_tested", False),
        )

        report_id = f"CC-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return CommandCenterReport(
            report_id=report_id,
            posture=posture,
            active_incidents=incidents,
            heatmap=heatmap,
            factory_rankings=rankings,
            governance_health=gov,
            scaling_pressures=pressures,
            cost_trend=cost,
            recovery_readiness=readiness,
            summary=f"Platform posture: {posture.overall_status}, {len(incidents)} active incidents, recovery readiness: {readiness.grade}",
            overall_posture=posture.overall_status,
        )
