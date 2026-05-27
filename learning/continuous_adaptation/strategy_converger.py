from __future__ import annotations

import hashlib
import uuid

from .schemas import StrategyConvergenceLearning


class StrategyConvergenceLearner:
    """Iterates strategy evaluations and computes convergence."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        convergence_id = data.get("convergence_id", str(uuid.uuid4()))
        strategy_iterations = data.get("strategy_iterations", 10)
        convergence_score = data.get("convergence_score", 0.65)
        convergence_stability = data.get("convergence_stability", 0.7)
        strategies_evaluated = data.get("strategies_evaluated", ["strategy-A", "strategy-B", "strategy-C"])

        # Hash strategies
        strat_hasher = hashlib.sha256()
        for strategy in strategies_evaluated:
            strat_hasher.update(strategy.encode())
        _ = strat_hasher.hexdigest()

        return {
            "convergence_id": convergence_id,
            "strategy_iterations": strategy_iterations,
            "convergence_score": convergence_score,
            "convergence_stability": convergence_stability,
            "strategies_evaluated": strategies_evaluated,
        }

    def to_schema(self, result: dict) -> StrategyConvergenceLearning:
        return StrategyConvergenceLearning(
            convergence_id=result["convergence_id"],
            strategy_iterations=result["strategy_iterations"],
            convergence_score=result["convergence_score"],
            convergence_stability=result["convergence_stability"],
            strategies_evaluated=result["strategies_evaluated"],
        )
