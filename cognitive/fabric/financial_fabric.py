"""cognitive/fabric/financial_fabric — financial intelligence fabric"""

from __future__ import annotations

import uuid

from cognitive.fabric.schemas import FinancialIntelligence


class FinancialIntelligenceFabric:
    """Analyzes financial data for cross-domain intelligence."""

    def analyze(self, data: dict | None = None) -> dict:
        data = data or {}

        monthly_spend = data.get("monthly_spend", 0.0)
        budget = data.get("monthly_budget", 10000.0)
        budget_util = (monthly_spend / budget * 100) if budget > 0 else 0.0

        return {
            "monthly_spend": monthly_spend,
            "budget_utilization_pct": round(min(100.0, budget_util), 2),
            "cost_per_transaction": data.get("cost_per_transaction", 0.0),
            "savings_identified": data.get("savings_identified", 0.0),
            "roi_estimate_pct": data.get("roi_estimate_pct", 0.0),
            "waste_pct": data.get("waste_pct", 0.0),
        }

    def to_schema(self, result: dict) -> FinancialIntelligence:
        return FinancialIntelligence(
            intelligence_id=f"CF-FIN-{uuid.uuid4().hex[:8]}",
            monthly_spend=result["monthly_spend"],
            budget_utilization_pct=result["budget_utilization_pct"],
            cost_per_transaction=result["cost_per_transaction"],
            savings_identified=result["savings_identified"],
            roi_estimate_pct=result["roi_estimate_pct"],
            waste_pct=result["waste_pct"],
        )
