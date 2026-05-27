from __future__ import annotations

import hashlib
import threading
import uuid
from datetime import datetime
from typing import Optional

from .adaptation_controller import BoundedAdaptationController
from .correction_ingestor import OperatorCorrectionIngestor
from .learning_governor import OnlineLearningGovernor
from .policy_feedback_optimizer import PolicyFeedbackOptimizer
from .prompt_evolver import AdaptivePromptEvolver
from .rca_reinforcer import RCAOutcomeReinforcer
from .schemas import ContinuousAdaptationReport
from .strategy_converger import StrategyConvergenceLearner

PREFIX = "LCA"


class ContinuousAdaptationEngine:
    """Singleton orchestration engine for continuous adaptation assessment."""

    _instance: Optional[ContinuousAdaptationEngine] = None
    _lock: threading.Lock = threading.Lock()

    def __init__(self) -> None:
        self.governor = OnlineLearningGovernor()
        self.evolver = AdaptivePromptEvolver()
        self.reinforcer = RCAOutcomeReinforcer()
        self.feedback_optimizer = PolicyFeedbackOptimizer()
        self.correction_ingestor = OperatorCorrectionIngestor()
        self.strategy_converger = StrategyConvergenceLearner()
        self.adaptation_controller = BoundedAdaptationController()

    @classmethod
    def get_instance(cls) -> ContinuousAdaptationEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def _generate_report_id(self) -> str:
        return f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

    def _compute_overall_score(
        self,
        reinforcement_score: Optional[float],
        optimization_gain: Optional[float],
        convergence_score: Optional[float],
        adaptation_safety_score: Optional[float],
    ) -> float:
        scores: list[float] = []
        for s in [reinforcement_score, optimization_gain, convergence_score, adaptation_safety_score]:
            if s is not None:
                scores.append(s)
        if not scores:
            return 0.0
        return sum(scores) / len(scores)

    def assess(self, data: dict | None = None) -> ContinuousAdaptationReport:
        data = data or {}

        gov_data = data.get("online_learning_governance", data)
        gov_result = self.governor.run(gov_data if isinstance(gov_data, dict) else data)
        governance = self.governor.to_schema(gov_result)

        evo_data = data.get("adaptive_prompt_evolution", data)
        evo_result = self.evolver.run(evo_data if isinstance(evo_data, dict) else data)
        evolution = self.evolver.to_schema(evo_result)

        rca_data = data.get("rca_outcome_reinforcement", data)
        rca_result = self.reinforcer.run(rca_data if isinstance(rca_data, dict) else data)
        reinforcement = self.reinforcer.to_schema(rca_result)

        pol_data = data.get("policy_feedback_optimization", data)
        pol_result = self.feedback_optimizer.run(pol_data if isinstance(pol_data, dict) else data)
        policy_opt = self.feedback_optimizer.to_schema(pol_result)

        corr_data = data.get("operator_correction_ingestion", data)
        corr_result = self.correction_ingestor.run(corr_data if isinstance(corr_data, dict) else data)
        correction = self.correction_ingestor.to_schema(corr_result)

        strat_data = data.get("strategy_convergence_learning", data)
        strat_result = self.strategy_converger.run(strat_data if isinstance(strat_data, dict) else data)
        convergence = self.strategy_converger.to_schema(strat_result)

        adapt_data = data.get("bounded_autonomous_adaptation", data)
        adapt_result = self.adaptation_controller.run(adapt_data if isinstance(adapt_data, dict) else data)
        adaptation = self.adaptation_controller.to_schema(adapt_result)

        overall = self._compute_overall_score(
            reinforcement.reinforcement_score,
            policy_opt.optimization_gain,
            convergence.convergence_score,
            adaptation.adaptation_safety_score,
        )

        report_id = self._generate_report_id()

        return ContinuousAdaptationReport(
            report_id=report_id,
            generated_at=datetime.utcnow(),
            online_learning_governance=governance,
            adaptive_prompt_evolution=evolution,
            rca_outcome_reinforcement=reinforcement,
            policy_feedback_optimization=policy_opt,
            operator_correction_ingestion=correction,
            strategy_convergence_learning=convergence,
            bounded_autonomous_adaptation=adaptation,
            overall_adaptation_score=overall,
            summary=f"Continuous adaptation assessment completed with overall score: {overall:.4f}",
        )
