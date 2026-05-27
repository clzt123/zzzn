"""risk/predictive/engine — singleton predictive risk engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

from risk.predictive.schemas import (
    CascadingEnterpriseRisk,
    EnterpriseRiskReport,
    GovernanceDriftRisk,
    OperationalSaturationForecast,
    RegionalInstabilityForecast,
    ReliabilityCollapsePrediction,
    VendorDependencyRisk,
)
from risk.predictive.cascading_predictor import CascadingEnterpriseRiskPredictor
from risk.predictive.instability_forecaster import RegionalInstabilityForecaster
from risk.predictive.vendor_risk_analyzer import VendorDependencyRiskAnalyzer
from risk.predictive.governance_drift_detector import GovernanceDriftRiskDetector
from risk.predictive.saturation_forecaster import OperationalSaturationForecaster
from risk.predictive.collapse_predictor import ReliabilityCollapsePredictor
from risk.predictive.risk_score_calculator import EnterpriseRiskScoreCalculator

PREFIX = "RP"


class PredictiveRiskEngine:
    """Singleton engine composing all predictive risk analyzers and producing a unified report."""

    _instance: PredictiveRiskEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.cascading_predictor = CascadingEnterpriseRiskPredictor()
        self.instability_forecaster = RegionalInstabilityForecaster()
        self.vendor_analyzer = VendorDependencyRiskAnalyzer()
        self.drift_detector = GovernanceDriftRiskDetector()
        self.saturation_forecaster = OperationalSaturationForecaster()
        self.collapse_predictor = ReliabilityCollapsePredictor()
        self.score_calculator = EnterpriseRiskScoreCalculator()

    @classmethod
    def get_instance(cls) -> PredictiveRiskEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict | None = None) -> EnterpriseRiskReport:
        data = data or {}

        all_cascading: list[CascadingEnterpriseRisk] = []
        all_instability: list[RegionalInstabilityForecast] = []
        all_vendor: list[VendorDependencyRisk] = []
        all_drift: list[GovernanceDriftRisk] = []
        all_saturation: list[OperationalSaturationForecast] = []
        all_collapse: list[ReliabilityCollapsePrediction] = []

        risk_scores: dict[str, float] = {}

        # 1. Cascading Risk
        cascading_data = data.get("cascading_data", {})
        if cascading_data:
            c_result = self.cascading_predictor.predict(cascading_data)
            schema = self.cascading_predictor.to_schema(c_result)
            all_cascading.append(schema)
            risk_scores["cascading"] = schema.probability_of_cascade

        # 2. Instability
        instability_data = data.get("instability_data", {})
        if instability_data:
            i_result = self.instability_forecaster.forecast(instability_data)
            all_instability.append(self.instability_forecaster.to_schema(i_result))
            risk_scores["instability"] = i_result["instability_score"]

        # 3. Vendor Risk
        vendor_data = data.get("vendor_data", {})
        if vendor_data:
            v_result = self.vendor_analyzer.analyze(vendor_data)
            all_vendor.append(self.vendor_analyzer.to_schema(v_result))
            risk_scores["vendor"] = v_result["risk_score"]

        # 4. Governance Drift
        drift_data = data.get("drift_data", {})
        if drift_data:
            d_result = self.drift_detector.detect(drift_data)
            all_drift.append(self.drift_detector.to_schema(d_result))
            risk_scores["governance_drift"] = d_result["drift_magnitude"]

        # 5. Saturation
        saturation_data = data.get("saturation_data", {})
        if saturation_data:
            s_result = self.saturation_forecaster.forecast(saturation_data)
            all_saturation.append(self.saturation_forecaster.to_schema(s_result))
            risk_scores["saturation"] = s_result["current_utilization_pct"]

        # 6. Collapse
        collapse_data = data.get("collapse_data", {})
        if collapse_data:
            col_result = self.collapse_predictor.predict(collapse_data)
            all_collapse.append(self.collapse_predictor.to_schema(col_result))
            risk_scores["collapse"] = col_result["collapse_probability"]

        # Overall risk score
        score_result = self.score_calculator.calculate(risk_scores)
        overall_risk = score_result["overall_risk_score"]

        # Summary
        summary_parts: list[str] = []
        if all_cascading:
            summary_parts.append(f"Cascade risk: {all_cascading[0].probability_of_cascade:.1f}%")
        if all_instability:
            summary_parts.append(f"Instability: {all_instability[0].region_id} = {all_instability[0].instability_score:.1f}")
        if all_vendor:
            summary_parts.append(f"Vendor risk: {all_vendor[0].vendor_name} ({all_vendor[0].risk_score:.1f})")
        if all_drift:
            summary_parts.append(f"Governance drift: {all_drift[0].policy_area} ({all_drift[0].drift_direction})")
        if all_collapse:
            summary_parts.append(f"Collapse: {all_collapse[0].system_component} ({all_collapse[0].collapse_probability:.1f}%)")

        summary = "; ".join(summary_parts) if summary_parts else "No data available"

        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return EnterpriseRiskReport(
            report_id=report_id,
            cascading_risks=all_cascading,
            instability_forecasts=all_instability,
            vendor_risks=all_vendor,
            governance_drifts=all_drift,
            saturation_forecasts=all_saturation,
            collapse_predictions=all_collapse,
            overall_risk_score=overall_risk,
            summary=summary,
        )
