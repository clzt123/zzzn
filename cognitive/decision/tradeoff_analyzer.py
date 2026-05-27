"""cognitive/decision/tradeoff_analyzer — operational tradeoff analysis"""

from __future__ import annotations

import uuid

from cognitive.decision.schemas import CognitiveDecision


class OperationalTradeoffAnalyzer:
    """Analyzes tradeoffs between competing operational options using multi-factor scoring."""

    DEFAULT_WEIGHTS: dict[str, float] = {
        "reliability": 0.25,
        "cost": 0.20,
        "performance": 0.20,
        "security": 0.15,
        "maintainability": 0.10,
        "scalability": 0.10,
    }

    def analyze(
        self,
        options: list[dict] | None = None,
        weights: dict[str, float] | None = None,
    ) -> list[dict]:
        options = options or []
        weights = weights or self.DEFAULT_WEIGHTS

        scored: list[dict] = []
        for option in options:
            total = 0.0
            for factor, weight in weights.items():
                value = option.get(factor, 50)
                total += value * weight
            scored.append({**option, "tradeoff_score": round(total, 2)})

        scored.sort(key=lambda x: x.get("tradeoff_score", 0), reverse=True)
        return scored

    def best_option(
        self,
        options: list[dict] | None = None,
        weights: dict[str, float] | None = None,
    ) -> dict | None:
        results = self.analyze(options, weights)
        return results[0] if results else None

    def pareto_frontier(self, options: list[dict] | None = None) -> list[dict]:
        """Identify Pareto-optimal options (non-dominated set)."""
        options = options or []
        if not options:
            return []

        frontier: list[dict] = []
        for candidate in options:
            dominated = False
            for other in options:
                if candidate is other:
                    continue
                c_score = candidate.get("tradeoff_score", 0)
                o_score = other.get("tradeoff_score", 0)
                c_cost = candidate.get("cost", 0)
                o_cost = other.get("cost", 0)
                if o_score >= c_score and o_cost <= c_cost and (o_score > c_score or o_cost < c_cost):
                    dominated = True
                    break
            if not dominated:
                frontier.append(candidate)

        return frontier

    def to_decision(self, chosen: dict, rank: int) -> CognitiveDecision:
        decision_id = f"CD-DEC-{uuid.uuid4().hex[:8]}"
        return CognitiveDecision(
            decision_id=decision_id,
            decision_type="tradeoff",
            decision_label=f"Optimal tradeoff: {chosen.get('name', 'unknown')}",
            inputs_summary=f"Evaluated {rank} options",
            selected_option=chosen.get("name", "none"),
            confidence=chosen.get("tradeoff_score", 50.0),
            rationale=f"Best tradeoff with score {chosen.get('tradeoff_score', 0):.1f}",
            lineage_ref=f"{decision_id}-lineage",
        )
