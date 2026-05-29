"""executive/operational_command/engine â?singleton operational command engine (EOC)"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime
from typing import Any, Dict, Optional

from operations.executive.operational_command.command_center import OperationalCommandCenter
from operations.executive.operational_command.convergence_mapper import FactoryConvergenceMapper
from operations.executive.operational_command.truth_dashboard import ProductionTruthDashboardEngine
from operations.executive.operational_command.intervention_matrix import OperatorInterventionMatrixBuilder
from operations.executive.operational_command.risk_posture import LiveRiskPostureAnalyzer
from operations.executive.operational_command.adaptation_atlas import AdaptationGovernanceAtlasEngine
from operations.executive.operational_command.value_heatmap import BusinessValueHeatmapper
from operations.executive.operational_command.autonomy_readiness import OperationalAutonomyReadinessAssessor
from operations.executive.operational_command.schemas import OperationalCommandReport


class OperationalCommandEngine:
    """Singleton engine that composes all operational command components."""

    _instance: Optional[OperationalCommandEngine] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.command_center = OperationalCommandCenter()
        self.convergence_mapper = FactoryConvergenceMapper()
        self.truth_dashboard = ProductionTruthDashboardEngine()
        self.intervention_matrix = OperatorInterventionMatrixBuilder()
        self.risk_posture = LiveRiskPostureAnalyzer()
        self.adaptation_atlas = AdaptationGovernanceAtlasEngine()
        self.value_heatmap = BusinessValueHeatmapper()
        self.autonomy_readiness = OperationalAutonomyReadinessAssessor()

    @classmethod
    def get_instance(cls) -> OperationalCommandEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: Any | None = None) -> OperationalCommandReport:
        payload = data if isinstance(data, dict) else {}

        report_id = f"EOC-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        cc_result = self.command_center.run(payload.get("command_center"))
        fc_result = self.convergence_mapper.run(payload.get("convergence"))
        pt_result = self.truth_dashboard.run(payload.get("truth_dashboard"))
        oi_result = self.intervention_matrix.run(payload.get("intervention"))
        lr_result = self.risk_posture.run(payload.get("risk_posture"))
        ag_result = self.adaptation_atlas.run(payload.get("adaptation"))
        bv_result = self.value_heatmap.run(payload.get("value_heatmap"))
        oa_result = self.autonomy_readiness.run(payload.get("autonomy"))

        cc = self.command_center.to_schema(cc_result)
        fc = self.convergence_mapper.to_schema(fc_result)
        pt = self.truth_dashboard.to_schema(pt_result)
        oi = self.intervention_matrix.to_schema(oi_result)
        lr = self.risk_posture.to_schema(lr_result)
        ag = self.adaptation_atlas.to_schema(ag_result)
        bv = self.value_heatmap.to_schema(bv_result)
        oa = self.autonomy_readiness.to_schema(oa_result)

        overall = (
            cc.operational_uptime_pct
            + (1.0 - fc.divergence_score)
            + pt.production_truth_score
            + oi.matrix_coverage
            + lr.risk_posture_score
            + ag.governance_coverage
            + bv.heatmap_intensity
            + oa.readiness_score
        ) / 8.0

        return OperationalCommandReport(
            report_id=report_id,
            live_operational_command_center=cc,
            factory_convergence_map=fc,
            production_truth_dashboard=pt,
            operator_intervention_matrix=oi,
            live_risk_posture=lr,
            adaptation_governance_atlas=ag,
            business_value_heatmap=bv,
            operational_autonomy_readiness=oa,
            overall_command_score=overall,
        )
