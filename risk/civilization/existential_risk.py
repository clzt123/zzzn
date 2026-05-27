"""risk/civilization/existential_risk — existential operational risk scoring with survival probability"""

from __future__ import annotations

import uuid

from risk.civilization.schemas import ExistentialOperationalRisk

PREFIX = "RCV"


class ExistentialOperationalRiskAnalyzer:
    """Scores existential threats and computes survival probability with contingency planning."""

    def analyze(self, data: dict | None = None) -> dict:
        data = data or {}

        category = data.get("risk_category", "unknown")
        layers = data.get("affected_layers", [])
        threat_score = data.get("threat_score", 0.0)
        plans = data.get("contingency_plans", [])
        preparedness = data.get("preparedness_pct", 0.0)

        if isinstance(layers, list):
            affected = [str(l) for l in layers if l]
        else:
            affected = []

        # Existential threat score
        existential_score = min(100.0, float(threat_score))

        # Survival probability: base score adjusted by preparedness
        base_survival = max(0.0, 100.0 - existential_score)
        preparedness_boost = min(40.0, float(preparedness) * 0.4)
        survival = min(100.0, round(base_survival + preparedness_boost, 2))

        # Contingency plans
        plan_list: list[str] = []
        if isinstance(plans, list):
            plan_list = [str(p) for p in plans if p]
        if not plan_list and existential_score > 30:
            plan_list = ["Develop emergency response protocol"]

        return {
            "risk_category": str(category),
            "existential_threat_score": existential_score,
            "affected_civilization_layers": affected,
            "survival_probability": survival,
            "contingency_plans": plan_list,
        }

    def to_schema(self, result: dict) -> ExistentialOperationalRisk:
        return ExistentialOperationalRisk(
            risk_id=f"{PREFIX}-EOR-{uuid.uuid4().hex[:8]}",
            risk_category=result["risk_category"],
            existential_threat_score=result["existential_threat_score"],
            affected_civilization_layers=result["affected_civilization_layers"],
            survival_probability=result["survival_probability"],
            contingency_plans=result["contingency_plans"],
        )
