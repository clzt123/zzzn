"""operations/reliability/platform_score — platform-level aggregate reliability scoring"""

from __future__ import annotations

import uuid
from datetime import datetime

from operations.reliability.schemas import (
    FactoryReliabilityScore,
    PlatformReliabilityScore,
    SLOBreachPrediction,
)


class PlatformReliabilityScorer:
    """Computes platform-level aggregate reliability score via weighted composite.

    Weights: factories 0.3, llm_timeout 0.2, hallucination 0.2, backpressure 0.15, mes_avg 0.15.
    """

    _DEFAULT_WEIGHTS: dict[str, float] = {
        "factories": 0.30,
        "llm_timeout": 0.20,
        "hallucination": 0.20,
        "backpressure": 0.15,
        "mes_connectivity": 0.15,
    }

    def score(
        self,
        sse_stability: float = 100.0,
        llm_timeout_health: float = 100.0,
        hallucination_trend_health: float = 100.0,
        rca_accuracy: float = 100.0,
        tenant_isolation_health: float = 100.0,
        mes_connectivity_health: float = 100.0,
        queue_backpressure_health: float = 100.0,
        rollback_readiness: float = 100.0,
        factory_scores: list[FactoryReliabilityScore] | None = None,
        slo_predictions: list[SLOBreachPrediction] | None = None,
        weights: dict[str, float] | None = None,
    ) -> PlatformReliabilityScore:
        w = weights or self._DEFAULT_WEIGHTS

        factory_avg = 100.0
        if factory_scores:
            factory_avg = sum(f.overall_score for f in factory_scores) / len(factory_scores)

        overall = (
            w.get("factories", 0.30) * factory_avg
            + w.get("llm_timeout", 0.20) * llm_timeout_health
            + w.get("hallucination", 0.20) * hallucination_trend_health
            + w.get("backpressure", 0.15) * queue_backpressure_health
            + w.get("mes_connectivity", 0.15) * mes_connectivity_health
        )

        report_id = f"PLAT-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return PlatformReliabilityScore(
            report_id=report_id,
            generated_at=datetime.utcnow(),
            overall_score=round(overall, 2),
            sse_stability=round(sse_stability, 2),
            llm_timeout_health=round(llm_timeout_health, 2),
            hallucination_trend_health=round(hallucination_trend_health, 2),
            rca_accuracy=round(rca_accuracy, 2),
            tenant_isolation_health=round(tenant_isolation_health, 2),
            mes_connectivity_health=round(mes_connectivity_health, 2),
            queue_backpressure_health=round(queue_backpressure_health, 2),
            rollback_readiness=round(rollback_readiness, 2),
            factory_scores=factory_scores or [],
            slo_predictions=slo_predictions or [],
        )
