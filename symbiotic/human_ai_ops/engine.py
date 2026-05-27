from __future__ import annotations

import threading
import uuid
from datetime import datetime
from typing import Optional

from symbiotic.human_ai_ops.co_learning import OperatorCoLearningEngine
from symbiotic.human_ai_ops.trust_dynamics import AITrustDynamicModeler
from symbiotic.human_ai_ops.cognitive_load import CognitiveLoadOptimizer
from symbiotic.human_ai_ops.explainability_aug import ExplainabilityAugmenter
from symbiotic.human_ai_ops.decision_coevolution import HumanAIDecisionCoevolutionTracker
from symbiotic.human_ai_ops.performance_metric import SymbioticPerformanceMeasurer
from symbiotic.human_ai_ops.trust_calibration import TrustCalibrationEngine
from symbiotic.human_ai_ops.schemas import PREFIX, SymbioticOpsReport


__version__: str = "1.0.0"


class SymbioticOpsEngine:
    """Singleton engine that orchestrates all seven symbiotic operations components."""

    _instance: Optional[SymbioticOpsEngine] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self._co_learning = OperatorCoLearningEngine()
        self._trust_dynamics = AITrustDynamicModeler()
        self._cognitive_load = CognitiveLoadOptimizer()
        self._explainability = ExplainabilityAugmenter()
        self._decision_coevolution = HumanAIDecisionCoevolutionTracker()
        self._performance = SymbioticPerformanceMeasurer()
        self._trust_calibration = TrustCalibrationEngine()

    @classmethod
    def get_instance(cls) -> SymbioticOpsEngine:
        """Double-checked locking singleton accessor."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """Reset the singleton instance (useful for testing)."""
        with cls._lock:
            cls._instance = None

    def assess(self, data: Optional[dict] = None) -> SymbioticOpsReport:
        """Run all 7 components and return an aggregated SymbioticOpsReport."""
        if data is None:
            data = {}

        cl_result = self._co_learning.run(data.get("co_learning"))
        td_result = self._trust_dynamics.run(data.get("trust_dynamics"))
        clm_result = self._cognitive_load.run(data.get("cognitive_load"))
        ea_result = self._explainability.run(data.get("explainability"))
        dc_result = self._decision_coevolution.run(data.get("decision_coevolution"))
        pm_result = self._performance.run(data.get("performance"))
        tc_result = self._trust_calibration.run(data.get("trust_calibration"))

        co_learning = self._co_learning.to_schema(cl_result)
        trust_dynamics = self._trust_dynamics.to_schema(td_result)
        cognitive_load = self._cognitive_load.to_schema(clm_result)
        explainability = self._explainability.to_schema(ea_result)
        decision_coevolution = self._decision_coevolution.to_schema(dc_result)
        performance = self._performance.to_schema(pm_result)
        trust_calibration = self._trust_calibration.to_schema(tc_result)

        # overall_symbiotic_score = mean of:
        #   learning_gain, trust_score, (1.0-cognitive_load_index),
        #   augmentation_effectiveness, synergy_gain, performance_boost,
        #   abs(trust_calibration delta)
        tc_delta = abs(tc_result["calibration_delta"])
        overall = round(
            (
                cl_result["learning_gain"]
                + td_result["trust_score"]
                + (1.0 - clm_result["cognitive_load_index"])
                + ea_result["augmentation_effectiveness"]
                + dc_result["synergy_gain"]
                + pm_result["performance_boost"]
                + tc_delta
            )
            / 7.0,
            4,
        )
        overall = max(0.0, min(1.0, overall))

        # Build summary string
        summary_parts = [
            f"Co-Learning gain={cl_result['learning_gain']:.2f}",
            f"Trust score={td_result['trust_score']:.2f}",
            f"CLI={clm_result['cognitive_load_index']:.2f}",
            f"Aug effect={ea_result['augmentation_effectiveness']:.2f}",
            f"Synergy gain={dc_result['synergy_gain']:.2f}",
            f"Perf boost={pm_result['performance_boost']:.2f}",
            f"Calibrate delta={tc_delta:.2f}",
        ]
        summary = f"SymbioticOps Report ({overall:.2f}): " + "; ".join(summary_parts)

        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return SymbioticOpsReport(
            report_id=report_id,
            co_learning=co_learning,
            trust_dynamics=trust_dynamics,
            cognitive_load=cognitive_load,
            explainability=explainability,
            decision_coevolution=decision_coevolution,
            performance=performance,
            trust_calibration=trust_calibration,
            overall_symbiotic_score=overall,
            summary=summary,
        )
