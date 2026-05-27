"""risk/civilization/engine — singleton civilization risk engine composing all components"""

from __future__ import annotations

import hashlib
import threading
import uuid
from datetime import datetime

from risk.civilization.schemas import CivilizationRiskReport
from risk.civilization.collapse_predictor import CivilizationCollapsePredictor
from risk.civilization.fragmentation_detector import GovernanceFragmentationDetector
from risk.civilization.monoculture_detector import IntelligenceMonocultureDetector
from risk.civilization.instability_forecaster import EcosystemInstabilityForecaster
from risk.civilization.conflict_analyzer import SovereignConflictAnalyzer
from risk.civilization.divergence_analyzer import RegulatoryDivergenceAnalyzer
from risk.civilization.existential_risk import ExistentialOperationalRiskAnalyzer

PREFIX = "RCV"


class CivilizationRiskEngine:
    """Singleton engine composing all 7 civilization risk components and producing a unified report."""

    _instance: CivilizationRiskEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.collapse_predictor = CivilizationCollapsePredictor()
        self.fragmentation_detector = GovernanceFragmentationDetector()
        self.monoculture_detector = IntelligenceMonocultureDetector()
        self.instability_forecaster = EcosystemInstabilityForecaster()
        self.conflict_analyzer = SovereignConflictAnalyzer()
        self.divergence_analyzer = RegulatoryDivergenceAnalyzer()
        self.existential_risk_analyzer = ExistentialOperationalRiskAnalyzer()

    @classmethod
    def get_instance(cls) -> CivilizationRiskEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict | None = None) -> CivilizationRiskReport:
        data = data or {}

        collapse_predictions = []
        fragmentation_detections = []
        monoculture_detections = []
        instability_forecasts = []
        conflict_probabilities = []
        divergences = []
        existential_risks = []

        risk_scores: dict[str, float] = {}

        # 1. Collapse Prediction
        collapse_data = data.get("collapse_data", {})
        if collapse_data:
            c_result = self.collapse_predictor.predict(collapse_data)
            collapse_predictions.append(self.collapse_predictor.to_schema(c_result))
            risk_scores["collapse"] = c_result["collapse_probability"]

        # 2. Fragmentation Detection
        fragmentation_data = data.get("fragmentation_data", {})
        if fragmentation_data:
            f_result = self.fragmentation_detector.detect(fragmentation_data)
            fragmentation_detections.append(self.fragmentation_detector.to_schema(f_result))
            risk_scores["fragmentation"] = f_result["fragmentation_index"]

        # 3. Monoculture Detection
        monoculture_data = data.get("monoculture_data", {})
        if monoculture_data:
            m_result = self.monoculture_detector.detect(monoculture_data)
            monoculture_detections.append(self.monoculture_detector.to_schema(m_result))
            risk_scores["monoculture"] = m_result["diversity_deficit_pct"]

        # 4. Instability Forecast
        instability_data = data.get("instability_data", {})
        if instability_data:
            i_result = self.instability_forecaster.forecast(instability_data)
            instability_forecasts.append(self.instability_forecaster.to_schema(i_result))
            risk_scores["instability"] = i_result["instability_probability"]

        # 5. Conflict Analysis
        conflict_data = data.get("conflict_data", {})
        if conflict_data:
            sc_result = self.conflict_analyzer.analyze(conflict_data)
            conflict_probabilities.append(self.conflict_analyzer.to_schema(sc_result))
            risk_scores["conflict"] = sc_result["conflict_probability"]

        # 6. Divergence Analysis
        divergence_data = data.get("divergence_data", {})
        if divergence_data:
            d_result = self.divergence_analyzer.analyze(divergence_data)
            divergences.append(self.divergence_analyzer.to_schema(d_result))
            risk_scores["divergence"] = d_result["divergence_index"]

        # 7. Existential Risk
        existential_data = data.get("existential_data", {})
        if existential_data:
            e_result = self.existential_risk_analyzer.analyze(existential_data)
            existential_risks.append(self.existential_risk_analyzer.to_schema(e_result))
            risk_scores["existential"] = e_result["existential_threat_score"]

        # Overall risk score: weighted average
        if risk_scores:
            overall = round(sum(risk_scores.values()) / len(risk_scores), 2)
        else:
            overall = 0.0

        # Civilization resilience: inverse of overall risk
        resilience = max(0.0, round(100.0 - overall, 2))

        # Summary
        summary_parts: list[str] = []
        if collapse_predictions:
            summary_parts.append(f"Collapse risk: {collapse_predictions[0].collapse_probability:.1f}%")
        if fragmentation_detections:
            summary_parts.append(f"Fragmentation: {fragmentation_detections[0].fragmentation_index:.1f}")
        if monoculture_detections:
            summary_parts.append(f"Monoculture risk: {monoculture_detections[0].monoculture_risk}")
        if instability_forecasts:
            summary_parts.append(f"Instability: {instability_forecasts[0].ecosystem_ref} = {instability_forecasts[0].instability_probability:.1f}%")
        if conflict_probabilities:
            summary_parts.append(f"Conflict: {conflict_probabilities[0].conflict_probability:.1f}% ({conflict_probabilities[0].escalation_risk})")
        if divergences:
            summary_parts.append(f"Divergence: {divergences[0].divergence_index:.1f}")
        if existential_risks:
            summary_parts.append(f"Existential threat: {existential_risks[0].existential_threat_score:.1f}")

        summary = "; ".join(summary_parts) if summary_parts else "No data available"

        # Report ID with hash suffix
        ts = datetime.utcnow()
        hash_input = f"{PREFIX}-{ts.isoformat()}-{uuid.uuid4().hex}"
        hash_suffix = hashlib.sha256(hash_input.encode()).hexdigest()[:8]
        report_id = f"{PREFIX}-{ts.strftime('%Y%m%d-%H%M%S')}-{hash_suffix}"

        return CivilizationRiskReport(
            report_id=report_id,
            collapse_predictions=collapse_predictions,
            fragmentation_detections=fragmentation_detections,
            monoculture_detections=monoculture_detections,
            instability_forecasts=instability_forecasts,
            conflict_probabilities=conflict_probabilities,
            divergences=divergences,
            existential_risks=existential_risks,
            overall_risk_score=overall,
            civilization_resilience_score=resilience,
            summary=summary,
        )
