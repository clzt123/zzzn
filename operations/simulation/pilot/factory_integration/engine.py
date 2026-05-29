from __future__ import annotations

import threading
from typing import Any, Optional

from operations.simulation.pilot.factory_integration.schemas import FactoryPilotReport

from operations.simulation.pilot.factory_integration.shadow_rca import ShadowRCATracker
from operations.simulation.pilot.factory_integration.operator_trust import OperatorTrustScorer
from operations.simulation.pilot.factory_integration.mttr_tracker import MTTRImprovementTracker
from operations.simulation.pilot.factory_integration.scrap_tracker import ScrapReductionTracker
from operations.simulation.pilot.factory_integration.hallucination_monitor import HallucinationRateMonitor
from operations.simulation.pilot.factory_integration.false_positive import FalsePositiveRateTracker
from operations.simulation.pilot.factory_integration.mes_adapter import MESDataIngestionAdapter


class FactoryPilotEngine:
    """Singleton engine composing all 7 Factory Pilot components."""

    _instance: Optional[FactoryPilotEngine] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        if not hasattr(self, "_initialized"):
            self._initialized: bool = True
            self.shadow_rca: ShadowRCATracker = ShadowRCATracker()
            self.operator_trust: OperatorTrustScorer = OperatorTrustScorer()
            self.mttr_tracker: MTTRImprovementTracker = MTTRImprovementTracker()
            self.scrap_tracker: ScrapReductionTracker = ScrapReductionTracker()
            self.hallucination: HallucinationRateMonitor = HallucinationRateMonitor()
            self.false_positive: FalsePositiveRateTracker = FalsePositiveRateTracker()
            self.mes_adapter: MESDataIngestionAdapter = MESDataIngestionAdapter()

    @classmethod
    def get_instance(cls) -> FactoryPilotEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict[str, Any] | None = None) -> FactoryPilotReport:
        if data is None:
            data = {}

        sr_result = self.shadow_rca.run(data.get("shadow_rca"))
        ot_result = self.operator_trust.run(data.get("operator_trust"))
        mt_result = self.mttr_tracker.run(data.get("mttr"))
        sc_result = self.scrap_tracker.run(data.get("scrap"))
        hl_result = self.hallucination.run(data.get("hallucination"))
        fp_result = self.false_positive.run(data.get("false_positive"))
        me_result = self.mes_adapter.run(data.get("mes"))

        sr = self.shadow_rca.to_schema(sr_result)
        ot = self.operator_trust.to_schema(ot_result)
        mt = self.mttr_tracker.to_schema(mt_result)
        sc = self.scrap_tracker.to_schema(sc_result)
        hl = self.hallucination.to_schema(hl_result)
        fp = self.false_positive.to_schema(fp_result)
        me = self.mes_adapter.to_schema(me_result)

        scores: list[float] = []
        scores.append(sr.rca_accuracy)
        scores.append(ot.trust_score)
        scores.append(mt.improvement_pct)
        scores.append(sc.reduction_pct)
        hl_rate = 1.0 - hl.hallucination_rate
        scores.append(hl_rate)
        fp_rate = 1.0 - fp.false_positive_rate
        scores.append(fp_rate)
        scores.append(min(1.0, me.ingestion_rate / 1000.0))

        if scores:
            overall = round(sum(scores) / len(scores), 4)
        else:
            overall = 0.0

        summary_parts: list[str] = []
        if sr.rca_accuracy >= 0.8:
            summary_parts.append(f"Shadow RCA accuracy: {sr.rca_accuracy:.2f}")
        if ot.trust_score >= 0.7:
            summary_parts.append(f"Operator trust: {ot.trust_score:.2f}")
        if mt.improvement_pct >= 0.2:
            summary_parts.append(f"MTTR improvement: {mt.improvement_pct:.2%}")
        if sc.reduction_pct > 0:
            summary_parts.append(f"Scrap reduction: {sc.reduction_pct:.2%}")
        if hl.hallucination_rate < 0.1:
            summary_parts.append(f"Hallucination rate: {hl.hallucination_rate:.2%}")
        if fp.false_positive_rate < 0.15:
            summary_parts.append(f"False positive rate: {fp.false_positive_rate:.2%}")
        summary_parts.append(f"Overall score: {overall:.2f}")

        return FactoryPilotReport(
            shadow_mode_rca=sr,
            operator_trust_metrics=ot,
            mttr_improvement=mt,
            scrap_reduction_tracking=sc,
            hallucination_rate=hl,
            false_positive_rate=fp,
            mes_data_ingestion=me,
            overall_pilot_score=overall,
            summary=" | ".join(summary_parts),
        )
