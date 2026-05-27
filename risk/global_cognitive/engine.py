"""risk/global_cognitive/engine — singleton global cognitive risk engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

from risk.global_cognitive.schemas import (
    AIGovernanceCollapseDetection,
    EnterpriseSystemicRisk,
    GeopoliticalDependencyModel,
    GlobalCognitiveRiskReport,
    MitigationStrategyGraph,
    RegulatoryDriftPrediction,
    SovereignInstabilityForecast,
    WorldwideOperationalRisk,
)
from risk.global_cognitive.operational_risk import WorldwideOperationalRiskAnalyzer
from risk.global_cognitive.instability_forecaster import SovereignInstabilityForecaster
from risk.global_cognitive.regulatory_drift import RegulatoryDriftPredictor
from risk.global_cognitive.governance_collapse import AIGovernanceCollapseDetector
from risk.global_cognitive.systemic_risk import EnterpriseSystemicRiskAnalyzer
from risk.global_cognitive.geopolitical_modeler import GeopoliticalDependencyModeler
from risk.global_cognitive.mitigation_grapher import MitigationStrategyGrapher

PREFIX = "RGC"


class GlobalCognitiveRiskEngine:
    """Singleton engine composing all global cognitive risk components and producing a unified report."""

    _instance: GlobalCognitiveRiskEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.operational_risk_analyzer = WorldwideOperationalRiskAnalyzer()
        self.instability_forecaster = SovereignInstabilityForecaster()
        self.regulatory_drift_predictor = RegulatoryDriftPredictor()
        self.governance_collapse_detector = AIGovernanceCollapseDetector()
        self.systemic_risk_analyzer = EnterpriseSystemicRiskAnalyzer()
        self.geopolitical_modeler = GeopoliticalDependencyModeler()
        self.mitigation_grapher = MitigationStrategyGrapher()

    @classmethod
    def get_instance(cls) -> GlobalCognitiveRiskEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict | None = None) -> GlobalCognitiveRiskReport:
        data = data or {}

        all_operational: list[WorldwideOperationalRisk] = []
        all_instability: list[SovereignInstabilityForecast] = []
        all_regulatory: list[RegulatoryDriftPrediction] = []
        all_governance: list[AIGovernanceCollapseDetection] = []
        all_systemic: list[EnterpriseSystemicRisk] = []
        all_geopolitical: list[GeopoliticalDependencyModel] = []
        all_mitigation: list[MitigationStrategyGraph] = []

        risk_scores: dict[str, float] = {}

        # 1. Operational Risk
        operational_data = data.get("operational_risk_data", {})
        if operational_data:
            o_result = self.operational_risk_analyzer.analyze(operational_data)
            all_operational.append(self.operational_risk_analyzer.to_schema(o_result))
            risk_scores["operational_risk"] = o_result["sovereign_risk_index"]

        # 2. Sovereign Instability
        instability_data = data.get("instability_data", {})
        if instability_data:
            i_result = self.instability_forecaster.forecast(instability_data)
            all_instability.append(self.instability_forecaster.to_schema(i_result))
            risk_scores["instability"] = i_result["instability_score"]

        # 3. Regulatory Drift
        regulatory_data = data.get("regulatory_drift_data", {})
        if regulatory_data:
            r_result = self.regulatory_drift_predictor.predict(regulatory_data)
            all_regulatory.append(self.regulatory_drift_predictor.to_schema(r_result))
            risk_scores["regulatory_drift"] = r_result["drift_magnitude"]

        # 4. AI Governance Collapse
        governance_data = data.get("governance_collapse_data", {})
        if governance_data:
            g_result = self.governance_collapse_detector.detect(governance_data)
            all_governance.append(self.governance_collapse_detector.to_schema(g_result))
            risk_scores["governance_collapse"] = 100.0 - g_result["governance_stability_score"]

        # 5. Systemic Risk
        systemic_data = data.get("systemic_risk_data", {})
        if systemic_data:
            s_result = self.systemic_risk_analyzer.analyze(systemic_data)
            all_systemic.append(self.systemic_risk_analyzer.to_schema(s_result))
            risk_scores["systemic_risk"] = s_result["systemic_failure_probability"]

        # 6. Geopolitical Dependencies
        geopolitical_data = data.get("geopolitical_data", {})
        if geopolitical_data:
            geo_result = self.geopolitical_modeler.model(geopolitical_data)
            all_geopolitical.append(self.geopolitical_modeler.to_schema(geo_result))
            risk_scores["geopolitical"] = geo_result["risk_exposure_score"]

        # 7. Mitigation Strategies
        mitigation_data = data.get("mitigation_data", {})
        if mitigation_data:
            m_result = self.mitigation_grapher.graph(mitigation_data)
            all_mitigation.append(self.mitigation_grapher.to_schema(m_result))
            risk_scores["mitigation"] = 100.0 - m_result["coverage_pct"]

        # Overall risk score
        overall = sum(risk_scores.values()) / max(len(risk_scores), 1) if risk_scores else 0.0

        # Summary
        summary_parts: list[str] = []
        if all_operational:
            summary_parts.append(f"Operational risk index: {all_operational[0].sovereign_risk_index:.1f}")
        if all_instability:
            summary_parts.append(f"Instability: {all_instability[0].sovereign_region} = {all_instability[0].instability_score:.1f}")
        if all_regulatory:
            summary_parts.append(f"Regulatory drift: {all_regulatory[0].jurisdiction} ({all_regulatory[0].drift_direction})")
        if all_governance:
            summary_parts.append(f"Governance stability: {all_governance[0].governance_stability_score:.1f}")
        if all_systemic:
            summary_parts.append(f"Systemic risk: {all_systemic[0].systemic_failure_probability:.1f}%")
        if all_geopolitical:
            summary_parts.append(f"Geopolitical exposure: {all_geopolitical[0].risk_exposure_score:.1f}")
        if all_mitigation:
            summary_parts.append(f"Mitigation coverage: {all_mitigation[0].coverage_pct:.1f}%")

        summary = "; ".join(summary_parts) if summary_parts else "No data available"

        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return GlobalCognitiveRiskReport(
            report_id=report_id,
            operational_risk_data=all_operational,
            instability_data=all_instability,
            regulatory_drift_data=all_regulatory,
            governance_collapse_data=all_governance,
            systemic_risk_data=all_systemic,
            geopolitical_data=all_geopolitical,
            mitigation_data=all_mitigation,
            overall_risk_score=round(overall, 2),
            summary=summary,
        )
