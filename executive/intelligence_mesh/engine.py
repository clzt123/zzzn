"""executive/intelligence_mesh/engine — singleton executive intelligence engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

from executive.intelligence_mesh.schemas import (
    AutonomousReadinessIndex,
    CognitiveGovernancePosture,
    EnterprisePostureMap,
    ExecutiveIntelligenceReport,
    FederationIntelligenceMap,
    PredictiveEnterpriseRisk,
    StrategicOptimizationOpportunity,
    WorldwideOperationalIntelligence,
)
from executive.intelligence_mesh.posture_analyzer import EnterprisePostureAnalyzer
from executive.intelligence_mesh.ops_intelligence import WorldwideOpsIntelligenceAnalyzer
from executive.intelligence_mesh.governance_posture import CognitiveGovernancePostureAnalyzer
from executive.intelligence_mesh.predictive_risk import PredictiveEnterpriseRiskAnalyzer
from executive.intelligence_mesh.strategic_optimization import StrategicOptimizationAnalyzer
from executive.intelligence_mesh.autonomous_readiness import AutonomousReadinessAnalyzer
from executive.intelligence_mesh.federation_intelligence import FederationIntelligenceAnalyzer

PREFIX = "EIM"


class ExecutiveIntelligenceEngine:
    """Singleton engine composing all executive intelligence analyzers and producing a unified report."""

    _instance: ExecutiveIntelligenceEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.posture_analyzer = EnterprisePostureAnalyzer()
        self.ops_analyzer = WorldwideOpsIntelligenceAnalyzer()
        self.governance_analyzer = CognitiveGovernancePostureAnalyzer()
        self.risk_analyzer = PredictiveEnterpriseRiskAnalyzer()
        self.optimization_analyzer = StrategicOptimizationAnalyzer()
        self.readiness_analyzer = AutonomousReadinessAnalyzer()
        self.federation_analyzer = FederationIntelligenceAnalyzer()

    @classmethod
    def get_instance(cls) -> ExecutiveIntelligenceEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict | None = None) -> ExecutiveIntelligenceReport:
        data = data or {}

        # 1. Enterprise Posture Map
        posture_map: EnterprisePostureMap | None = None
        posture_data = data.get("posture_data", {})
        if posture_data:
            pos_result = self.posture_analyzer.analyze(posture_data)
            posture_map = self.posture_analyzer.to_schema(pos_result)

        # 2. Worldwide Operational Intelligence
        ops_intel: WorldwideOperationalIntelligence | None = None
        ops_data = data.get("ops_data", {})
        if ops_data:
            ops_result = self.ops_analyzer.analyze(ops_data)
            ops_intel = self.ops_analyzer.to_schema(ops_result)

        # 3. Cognitive Governance Posture
        gov_posture: CognitiveGovernancePosture | None = None
        gov_data = data.get("governance_data", {})
        if gov_data:
            gov_result = self.governance_analyzer.analyze(gov_data)
            gov_posture = self.governance_analyzer.to_schema(gov_result)

        # 4. Predictive Enterprise Risk
        pred_risk: PredictiveEnterpriseRisk | None = None
        pred_data = data.get("predictive_data", {})
        if pred_data:
            pred_result = self.risk_analyzer.analyze(pred_data)
            pred_risk = self.risk_analyzer.to_schema(pred_result)

        # 5. Strategic Optimization Opportunities
        opportunities: list[StrategicOptimizationOpportunity] = []
        opt_data = data.get("optimization_data", {})
        if opt_data:
            opt_results = self.optimization_analyzer.analyze(opt_data)
            for r in opt_results:
                opportunities.append(self.optimization_analyzer.to_schema(r))

        # 6. Autonomous Readiness Index
        readiness: AutonomousReadinessIndex | None = None
        readiness_data = data.get("readiness_data", {})
        if readiness_data:
            read_result = self.readiness_analyzer.analyze(readiness_data)
            readiness = self.readiness_analyzer.to_schema(read_result)

        # 7. Federation Intelligence Map
        federation: FederationIntelligenceMap | None = None
        fed_data = data.get("federation_data", {})
        if fed_data:
            fed_result = self.federation_analyzer.analyze(fed_data)
            federation = self.federation_analyzer.to_schema(fed_result)

        # Overall intelligence score
        scores: list[float] = []
        if posture_map and posture_map.global_status == "healthy": scores.append(100)
        elif posture_map and posture_map.global_status == "degraded": scores.append(60)
        elif posture_map and posture_map.global_status == "critical": scores.append(30)
        if ops_intel: scores.append(ops_intel.failover_readiness_pct)
        if gov_posture: scores.append(gov_posture.audit_readiness_pct)
        if pred_risk: scores.append(100 - pred_risk.enterprise_risk_score)
        if readiness: scores.append(readiness.overall_readiness_pct)
        if federation: scores.append(federation.federation_health_score)
        overall = sum(scores) / len(scores) if scores else 50.0

        # Summary
        summary_parts: list[str] = []
        if posture_map:
            summary_parts.append(f"Posture: {posture_map.global_status} ({posture_map.total_regions} regions)")
        if ops_intel:
            summary_parts.append(f"Ops: {ops_intel.total_active_services} services, failover={ops_intel.failover_readiness_pct:.0f}%")
        if gov_posture:
            summary_parts.append(f"Governance: {gov_posture.total_policies} policies, {gov_posture.automated_enforcement_pct:.0f}% auto")
        if pred_risk:
            summary_parts.append(f"Risk: {pred_risk.enterprise_risk_score:.1f}/100, top={pred_risk.top_risk_category}")
        if readiness:
            summary_parts.append(f"Readiness: {readiness.overall_readiness_pct:.1f}%")
        if federation:
            summary_parts.append(f"Federation: {federation.federated_regions} regions, health={federation.federation_health_score:.1f}")

        summary = "; ".join(summary_parts) if summary_parts else "No data available"

        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return ExecutiveIntelligenceReport(
            report_id=report_id,
            posture_map=posture_map,
            operational_intelligence=ops_intel,
            governance_posture=gov_posture,
            predictive_risk=pred_risk,
            optimization_opportunities=opportunities,
            autonomous_readiness=readiness,
            federation_map=federation,
            summary=summary,
            overall_intelligence_score=round(overall, 2),
        )
