"""risk/transcendent/engine — singleton transcendent risk engine composing all 7 components"""

from __future__ import annotations

import hashlib
import threading
import uuid
from datetime import datetime
from typing import Any

from risk.transcendent.schemas import TranscendentRiskReport
from risk.transcendent.collapse_predictor import TranscendentCollapsePredictionEngine
from risk.transcendent.entropy_detector import IrreversibleGovernanceEntropyDetector
from risk.transcendent.instability_forecaster import MetaEcosystemInstabilityForecaster
from risk.transcendent.fragmentation_analyzer import SupraIntelligenceFragmentationAnalyzer
from risk.transcendent.extinction_risk import ConstitutionalExtinctionRiskAnalyzer
from risk.transcendent.existential_scoring import ExistentialContinuityScorer
from risk.transcendent.survivability_forecaster import CivilizationSurvivabilityForecaster

PREFIX = "RTX"


class TranscendentRiskEngine:
    """Singleton engine composing all 7 transcendent risk components and producing a unified report."""

    _instance: TranscendentRiskEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.collapse_predictor = TranscendentCollapsePredictionEngine()
        self.entropy_detector = IrreversibleGovernanceEntropyDetector()
        self.instability_forecaster = MetaEcosystemInstabilityForecaster()
        self.fragmentation_analyzer = SupraIntelligenceFragmentationAnalyzer()
        self.extinction_risk_analyzer = ConstitutionalExtinctionRiskAnalyzer()
        self.continuity_scorer = ExistentialContinuityScorer()
        self.survivability_forecaster = CivilizationSurvivabilityForecaster()

    @classmethod
    def get_instance(cls) -> TranscendentRiskEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict[str, Any] | None = None) -> TranscendentRiskReport:
        data = data or {}

        # 1. Collapse Prediction
        collapse_prediction = None
        collapse_data = data.get("collapse_data")
        if collapse_data:
            clp_result = self.collapse_predictor.predict(collapse_data)
            collapse_prediction = self.collapse_predictor.to_schema(clp_result)

        # 2. Governance Entropy
        governance_entropy = None
        entropy_data = data.get("entropy_data")
        if entropy_data:
            ent_result = self.entropy_detector.detect(entropy_data)
            governance_entropy = self.entropy_detector.to_schema(ent_result)

        # 3. Instability Forecast
        instability_forecast = None
        instability_data = data.get("instability_data")
        if instability_data:
            ins_result = self.instability_forecaster.forecast(instability_data)
            instability_forecast = self.instability_forecaster.to_schema(ins_result)

        # 4. Fragmentation
        fragmentation = None
        fragmentation_data = data.get("fragmentation_data")
        if fragmentation_data:
            frg_result = self.fragmentation_analyzer.analyze(fragmentation_data)
            fragmentation = self.fragmentation_analyzer.to_schema(frg_result)

        # 5. Extinction Risk
        extinction_risk = None
        extinction_data = data.get("extinction_data")
        if extinction_data:
            ext_result = self.extinction_risk_analyzer.analyze(extinction_data)
            extinction_risk = self.extinction_risk_analyzer.to_schema(ext_result)

        # 6. Continuity Score
        continuity_score = None
        continuity_data = data.get("continuity_data")
        if continuity_data:
            cnt_result = self.continuity_scorer.score(continuity_data)
            continuity_score = self.continuity_scorer.to_schema(cnt_result)

        # 7. Survivability Forecast
        survivability_forecast = None
        survivability_data = data.get("survivability_data")
        if survivability_data:
            sur_result = self.survivability_forecaster.forecast(survivability_data)
            survivability_forecast = self.survivability_forecaster.to_schema(sur_result)

        # Compute overall transcendent risk as weighted average of component scores.
        # Weights: collapse (2.0), entropy (1.5), instability (1.5), fragmentation (1.5),
        #          extinction (2.0), continuity-inverted (2.0), survivability-inverted (1.5)
        weighted_sum = 0.0
        total_weight = 0.0

        component_entries: list[tuple[float, float]] = []
        if collapse_prediction is not None:
            component_entries.append((collapse_prediction.collapse_probability, 2.0))
        if governance_entropy is not None:
            component_entries.append((governance_entropy.entropy_accumulation_rate, 1.5))
        if instability_forecast is not None:
            component_entries.append((instability_forecast.instability_index, 1.5))
        if fragmentation is not None:
            component_entries.append((fragmentation.fragmentation_severity, 1.5))
        if extinction_risk is not None:
            component_entries.append((extinction_risk.extinction_probability, 2.0))
        if continuity_score is not None:
            inverted_continuity = max(0.0, 100.0 - continuity_score.overall_existential_score)
            component_entries.append((inverted_continuity, 2.0))
        if survivability_forecast is not None:
            inverted_survivability = max(0.0, 100.0 - survivability_forecast.survivability_index)
            component_entries.append((inverted_survivability, 1.5))

        for raw_score, weight in component_entries:
            weighted_sum += raw_score * weight
            total_weight += weight

        if total_weight > 0.0:
            overall_transcendent_risk = round(weighted_sum / total_weight, 2)
        else:
            overall_transcendent_risk = 0.0

        # Build summary
        summary_parts: list[str] = []
        if collapse_prediction:
            clp = collapse_prediction
            summary_parts.append(
                f"Collapse probability: {clp.collapse_probability:.1f}% "
                f"(horizon: {clp.collapse_horizon_years:.0f}y, warnings: {clp.early_warning_count})"
            )
        if governance_entropy:
            ent = governance_entropy
            summary_parts.append(
                f"Entropy accumulation: {ent.entropy_accumulation_rate:.1f} "
                f"(irreversibility: {ent.irreversibility_ratio:.4f})"
            )
        if instability_forecast:
            ins = instability_forecast
            summary_parts.append(
                f"Instability index: {ins.instability_index:.1f} "
                f"(margin: {ins.stability_margin:.1f}, horizon: {ins.forecast_horizon_months:.0f}mo)"
            )
        if fragmentation:
            frg = fragmentation
            summary_parts.append(
                f"Fragmentation severity: {frg.fragmentation_severity:.1f} "
                f"(reintegration: {frg.reintegration_possible}, domains: {len(frg.fragmented_domains)})"
            )
        if extinction_risk:
            ext = extinction_risk
            summary_parts.append(
                f"Extinction probability: {ext.extinction_probability:.1f}% "
                f"(survival horizon: {ext.survival_horizon_years:.0f}y, mitigation: {ext.mitigation_effectiveness:.1f})"
            )
        if continuity_score:
            cnt = continuity_score
            summary_parts.append(
                f"Existential continuity: {cnt.overall_existential_score:.1f} "
                f"(resilience: {cnt.resilience_capacity:.1f}, adaptation: {cnt.adaptation_potential:.1f})"
            )
        if survivability_forecast:
            sur = survivability_forecast
            summary_parts.append(
                f"Survivability: {sur.survivability_index:.1f} "
                f"(trajectory: {sur.long_term_trajectory}, confidence: {sur.forecast_confidence:.1f})"
            )

        summary = "; ".join(summary_parts) if summary_parts else "No data available"

        # Generate report ID
        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return TranscendentRiskReport(
            report_id=report_id,
            collapse_prediction=collapse_prediction,
            governance_entropy=governance_entropy,
            instability_forecast=instability_forecast,
            fragmentation=fragmentation,
            extinction_risk=extinction_risk,
            continuity_score=continuity_score,
            survivability_forecast=survivability_forecast,
            overall_transcendent_risk=overall_transcendent_risk,
            summary=summary,
        )
