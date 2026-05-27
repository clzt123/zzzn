"""risk/existential/engine — singleton existential risk engine composing all 7 components"""

from __future__ import annotations

import hashlib
import threading
import uuid
from datetime import datetime
from typing import Any

from risk.existential.schemas import ExistentialRiskReport
from risk.existential.instability_detector import ExistentialGovernanceInstabilityDetector
from risk.existential.extinction_forecaster import CivilizationExtinctionForecaster
from risk.existential.collapse_predictor import SupraIntelligenceCollapsePredictionEngine
from risk.existential.monoculture_risk import EcosystemMonocultureRiskAnalyzer
from risk.existential.entropy_analyzer import ConstitutionalEntropyAnalyzer
from risk.existential.drift_detector import IrreversibleGovernanceDriftDetector
from risk.existential.survivability_scorer import CivilizationSurvivabilityScorer

PREFIX = "REX"


class ExistentialRiskEngine:
    """Singleton engine composing all 7 existential risk components and producing a unified report."""

    _instance: ExistentialRiskEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.instability_detector = ExistentialGovernanceInstabilityDetector()
        self.extinction_forecaster = CivilizationExtinctionForecaster()
        self.collapse_predictor = SupraIntelligenceCollapsePredictionEngine()
        self.monoculture_analyzer = EcosystemMonocultureRiskAnalyzer()
        self.entropy_analyzer = ConstitutionalEntropyAnalyzer()
        self.drift_detector = IrreversibleGovernanceDriftDetector()
        self.survivability_scorer = CivilizationSurvivabilityScorer()

    @classmethod
    def get_instance(cls) -> ExistentialRiskEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict[str, Any] | None = None) -> ExistentialRiskReport:
        data = data or {}

        # 1. Instability Detection
        instability = None
        instability_data = data.get("instability_data")
        if instability_data:
            det_result = self.instability_detector.detect(instability_data)
            instability = self.instability_detector.to_schema(det_result)

        # 2. Extinction Forecast
        extinction_forecast = None
        extinction_data = data.get("extinction_data")
        if extinction_data:
            ext_result = self.extinction_forecaster.forecast(extinction_data)
            extinction_forecast = self.extinction_forecaster.to_schema(ext_result)

        # 3. Collapse Prediction
        collapse_prediction = None
        collapse_data = data.get("collapse_data")
        if collapse_data:
            clp_result = self.collapse_predictor.predict(collapse_data)
            collapse_prediction = self.collapse_predictor.to_schema(clp_result)

        # 4. Monoculture Risk
        monoculture_risk = None
        monoculture_data = data.get("monoculture_data")
        if monoculture_data:
            mon_result = self.monoculture_analyzer.analyze(monoculture_data)
            monoculture_risk = self.monoculture_analyzer.to_schema(mon_result)

        # 5. Entropy Analysis
        entropy_analysis = None
        entropy_data = data.get("entropy_data")
        if entropy_data:
            ent_result = self.entropy_analyzer.analyze(entropy_data)
            entropy_analysis = self.entropy_analyzer.to_schema(ent_result)

        # 6. Drift Detection
        drift = None
        drift_data = data.get("drift_data")
        if drift_data:
            drf_result = self.drift_detector.detect(drift_data)
            drift = self.drift_detector.to_schema(drf_result)

        # 7. Survivability Scoring
        survivability_score = None
        survivability_data = data.get("survivability_data")
        if survivability_data:
            sur_result = self.survivability_scorer.score(survivability_data)
            survivability_score = self.survivability_scorer.to_schema(sur_result)

        # Compute overall existential risk
        risk_values: list[float] = []
        if instability:
            risk_values.append(instability.instability_index)
        if extinction_forecast:
            risk_values.append(extinction_forecast.extinction_probability)
        if collapse_prediction:
            risk_values.append(collapse_prediction.collapse_probability)
        if monoculture_risk:
            risk_values.append(monoculture_risk.monoculture_vulnerability)
        if entropy_analysis:
            risk_values.append(entropy_analysis.entropy_rate)
        if drift:
            risk_values.append(drift.drift_magnitude)

        if risk_values:
            overall_existential_risk = round(sum(risk_values) / len(risk_values), 2)
        else:
            overall_existential_risk = 0.0

        # Build summary
        summary_parts: list[str] = []
        if instability:
            summary_parts.append(f"Governance instability: {instability.instability_index:.1f} (cascade: {instability.cascade_risk:.1f})")
        if extinction_forecast:
            summary_parts.append(f"Extinction probability: {extinction_forecast.extinction_probability:.1f}% over {extinction_forecast.time_horizon_years:.0f}y (survival: {extinction_forecast.survival_probability:.1f}%)")
        if collapse_prediction:
            summary_parts.append(f"Collapse probability: {collapse_prediction.collapse_probability:.1f}% in {collapse_prediction.collapse_timeline_months:.0f}mo ({collapse_prediction.early_warning_signals} signals)")
        if monoculture_risk:
            summary_parts.append(f"Monoculture vulnerability: {monoculture_risk.monoculture_vulnerability:.1f} (diversity: {monoculture_risk.diversity_index:.4f})")
        if entropy_analysis:
            summary_parts.append(f"Entropy rate: {entropy_analysis.entropy_rate:.1f} (accel: {entropy_analysis.entropy_acceleration:.1f}, irreversibility: {entropy_analysis.irreversibility_threshold:.1f})")
        if drift:
            summary_parts.append(f"Governance drift: {drift.drift_magnitude:.1f} (recovery: {drift.recovery_possible})")
        if survivability_score:
            summary_parts.append(f"Survivability: {survivability_score.overall_survivability:.1f}")

        summary = "; ".join(summary_parts) if summary_parts else "No data available"

        # Generate report ID
        ts = datetime.utcnow()
        hash_input = f"{PREFIX}-{ts.isoformat()}-{uuid.uuid4().hex}"
        hash_suffix = hashlib.sha256(hash_input.encode()).hexdigest()[:8]
        report_id = f"{PREFIX}-{ts.strftime('%Y%m%d-%H%M%S')}-{hash_suffix}"

        return ExistentialRiskReport(
            report_id=report_id,
            instability=instability,
            extinction_forecast=extinction_forecast,
            collapse_prediction=collapse_prediction,
            monoculture_risk=monoculture_risk,
            entropy_analysis=entropy_analysis,
            drift=drift,
            survivability_score=survivability_score,
            overall_existential_risk=overall_existential_risk,
            summary=summary,
        )
