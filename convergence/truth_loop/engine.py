from __future__ import annotations

import threading
from typing import Any

from .schemas import TruthLoopReport
from .mes_truth import MESTruthIngestor
from .feedback_ingestion import OperatorFeedbackIngestor
from .delayed_outcome import DelayedOutcomeReconciler
from .recommendation_effectiveness import RecommendationEffectivenessScorer
from .causal_validator import LongHorizonCausalValidator
from .truth_convergence import TruthConvergenceMonitor
from .causal_linkage import CausalLinkageTracer


class TruthLoopEngine:
    """Singleton engine that orchestrates all truth loop components."""

    _instance: TruthLoopEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        if not hasattr(self, "_initialized"):
            self._initialized = True
            self._mes_truth = MESTruthIngestor()
            self._operator_feedback = OperatorFeedbackIngestor()
            self._delayed_outcome = DelayedOutcomeReconciler()
            self._recommendation = RecommendationEffectivenessScorer()
            self._causal_validator = LongHorizonCausalValidator()
            self._truth_convergence = TruthConvergenceMonitor()
            self._causal_linkage = CausalLinkageTracer()

    @classmethod
    def get_instance(cls) -> TruthLoopEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict[str, Any] | None = None) -> TruthLoopReport:
        data = data or {}

        mt_result = self._mes_truth.run(data.get("mes_truth", {}))
        of_result = self._operator_feedback.run(data.get("operator_feedback", {}))
        do_result = self._delayed_outcome.run(data.get("delayed_outcome", {}))
        re_result = self._recommendation.run(data.get("recommendation", {}))
        cv_result = self._causal_validator.run(data.get("causal_validation", {}))
        tc_result = self._truth_convergence.run(data.get("truth_convergence", {}))
        cl_result = self._causal_linkage.run(data.get("causal_linkage", {}))

        mt_schema = self._mes_truth.to_schema(mt_result)
        of_schema = self._operator_feedback.to_schema(of_result)
        do_schema = self._delayed_outcome.to_schema(do_result)
        re_schema = self._recommendation.to_schema(re_result)
        cv_schema = self._causal_validator.to_schema(cv_result)
        tc_schema = self._truth_convergence.to_schema(tc_result)
        cl_schema = self._causal_linkage.to_schema(cl_result)

        scores = [
            mt_schema.truth_accuracy,
            of_schema.feedback_acceptance_rate,
            do_schema.reconciliation_rate,
            re_schema.effectiveness_score,
            cv_schema.validation_confidence,
            tc_schema.convergence_rate,
            cl_schema.linkage_strength,
        ]
        overall = sum(scores) / len(scores) if scores else 0.0

        summary_parts = []
        if mt_schema.truth_events > 0:
            summary_parts.append(
                f"MES truth ingested {mt_schema.truth_events} events "
                f"at {(mt_schema.truth_accuracy * 100):.1f}% accuracy"
            )
        if of_schema.feedback_count > 0:
            summary_parts.append(
                f"Operator feedback {of_schema.feedback_count} items "
                f"at {(of_schema.feedback_acceptance_rate * 100):.1f}% acceptance"
            )
        if do_schema.delayed_outcomes > 0:
            summary_parts.append(
                f"Delayed outcomes {do_schema.reconciled_count}/{do_schema.delayed_outcomes} reconciled "
                f"(avg lag {(do_schema.avg_lag_days if do_schema else 0.0):.1f} days)"
            )
        if re_schema.recommendations_evaluated > 0:
            summary_parts.append(
                f"Recommendations {(re_schema.effectiveness_score * 100):.1f}% effective "
                f"({re_schema.effective_recommendations}/{re_schema.recommendations_evaluated})"
            )
        if cv_schema.causal_hypotheses > 0:
            summary_parts.append(
                f"Causal validation {(cv_schema.validation_confidence * 100):.1f}% confidence "
                f"over {(cv_schema.horizon_days if cv_schema else 0.0):.1f} days"
            )
        if tc_schema.divergence_episodes > 0:
            summary_parts.append(
                f"Truth convergence {(tc_schema.convergence_rate * 100):.1f}% "
                f"with {tc_schema.divergence_episodes} divergence episodes"
            )
        if cl_schema.causal_links > 0:
            summary_parts.append(
                f"Causal linkage {(cl_schema.linkage_strength * 100):.1f}% strength "
                f"({cl_schema.verified_links}/{cl_schema.causal_links} verified)"
            )

        if not summary_parts:
            summary_parts.append("Truth loop idle — no data ingested across any segment")

        return TruthLoopReport(
            mes_truth_ingestion=mt_schema,
            operator_feedback_ingestion=of_schema,
            delayed_outcome_reconciliation=do_schema,
            recommendation_effectiveness=re_schema,
            long_horizon_causal_validation=cv_schema,
            truth_convergence=tc_schema,
            causal_linkage_trace=cl_schema,
            overall_truth_loop_score=overall,
            summary="; ".join(summary_parts),
        )
