"""cognitive/decision/cost_balancer — reliability-to-cost balancing"""

from __future__ import annotations

import uuid

from cognitive.decision.schemas import CognitiveDecision


class ReliabilityCostBalancer:
    """Balances reliability targets against cost constraints to find optimal tradeoff points."""

    def balance(
        self,
        reliability_target: float = 99.9,
        cost_constraints: dict | None = None,
    ) -> dict:
        cost_constraints = cost_constraints or {}

        monthly_budget = cost_constraints.get("monthly_budget", 10000.0)
        current_cost = cost_constraints.get("current_cost", 5000.0)
        current_reliability = cost_constraints.get("current_reliability", 99.5)
        sla_minimum = cost_constraints.get("sla_minimum", 99.0)

        cost_headroom = monthly_budget - current_cost
        reliability_gap = max(0.0, reliability_target - current_reliability)

        balancing_score = 100.0
        if cost_headroom < 0:
            balancing_score -= 30
        if reliability_gap > 1.0:
            balancing_score -= 25
        elif reliability_gap > 0.5:
            balancing_score -= 15

        if current_reliability < sla_minimum:
            balancing_score -= 20

        recommendations: list[str] = []
        cost_per_nine = cost_headroom / max(reliability_gap, 0.01) if reliability_gap > 0 else 0

        if cost_per_nine > monthly_budget * 0.5:
            recommendations.append("Consider incremental reliability investment")
        if current_reliability < sla_minimum:
            recommendations.append("URGENT: reliability below SLA minimum")
        if cost_headroom > 0 and reliability_gap > 0:
            recommendations.append(f"Allocate up to ${cost_headroom:.0f} to close {reliability_gap:.2f}% gap")
        if reliability_gap <= 0:
            recommendations.append("Reliability target met; consider cost optimization")

        return {
            "balancing_score": round(max(0.0, min(100.0, balancing_score)), 2),
            "reliability_target": reliability_target,
            "current_reliability": current_reliability,
            "monthly_budget": monthly_budget,
            "current_cost": current_cost,
            "cost_headroom": cost_headroom,
            "reliability_gap": reliability_gap,
            "cost_per_nine": round(cost_per_nine, 2),
            "recommendations": recommendations,
        }

    def compare_scenarios(self, scenarios: list[dict] | None = None) -> list[dict]:
        scenarios = scenarios or []
        results: list[dict] = []
        for s in scenarios:
            result = self.balance(
                reliability_target=s.get("reliability_target", 99.9),
                cost_constraints={
                    "monthly_budget": s.get("monthly_budget", 10000.0),
                    "current_cost": s.get("current_cost", 5000.0),
                    "current_reliability": s.get("current_reliability", 99.5),
                    "sla_minimum": s.get("sla_minimum", 99.0),
                },
            )
            results.append({**s, "result": result})

        results.sort(key=lambda x: x["result"]["balancing_score"], reverse=True)
        return results

    def to_decision(self, result: dict) -> CognitiveDecision:
        decision_id = f"CD-DEC-{uuid.uuid4().hex[:8]}"
        return CognitiveDecision(
            decision_id=decision_id,
            decision_type="cost_benefit",
            decision_label=f"Cost-Reliability Balance (score={result.get('balancing_score', 0):.1f})",
            inputs_summary=f"Target={result.get('reliability_target')}%, Budget=${result.get('monthly_budget')}",
            selected_option=" ".join(result.get("recommendations", [])),
            confidence=result.get("balancing_score", 50.0),
            rationale=f"Gap={result.get('reliability_gap', 0):.2f}%, Headroom=${result.get('cost_headroom', 0):.0f}",
            lineage_ref=f"{decision_id}-lineage",
        )
