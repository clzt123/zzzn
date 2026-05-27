"""cognitive/decision/recovery_selector — adaptive recovery strategy selection"""

from __future__ import annotations

import uuid

from cognitive.decision.schemas import CognitiveDecision


class AdaptiveRecoverySelector:
    """Selects the optimal recovery strategy from available options for a given incident."""

    def select(
        self, incident: dict | None = None, available_strategies: list[dict] | None = None
    ) -> dict | None:
        incident = incident or {}
        available_strategies = available_strategies or []

        if not available_strategies:
            return None

        scored: list[dict] = []
        for strategy in available_strategies:
            recovery_time = strategy.get("estimated_recovery_time", 999)
            success_rate = strategy.get("success_rate", 50)
            risk = strategy.get("risk_level", 50)
            resource_cost = strategy.get("resource_cost", 50)

            score = (
                success_rate * 0.40
                + (100 - risk) * 0.30
                + max(0, 100 - recovery_time) * 0.20
                + (100 - resource_cost) * 0.10
            )

            scored.append({**strategy, "selection_score": round(score, 2)})

        scored.sort(key=lambda x: x.get("selection_score", 0), reverse=True)
        return scored[0]

    def rank_strategies(
        self, incident: dict | None = None, available_strategies: list[dict] | None = None
    ) -> list[dict]:
        incident = incident or {}
        available_strategies = available_strategies or []

        if not available_strategies:
            return []

        scored: list[dict] = []
        for strategy in available_strategies:
            recovery_time = strategy.get("estimated_recovery_time", 999)
            success_rate = strategy.get("success_rate", 50)
            risk = strategy.get("risk_level", 50)
            resource_cost = strategy.get("resource_cost", 50)

            score = (
                success_rate * 0.40
                + (100 - risk) * 0.30
                + max(0, 100 - recovery_time) * 0.20
                + (100 - resource_cost) * 0.10
            )

            scored.append({**strategy, "selection_score": round(score, 2)})

        scored.sort(key=lambda x: x.get("selection_score", 0), reverse=True)
        return scored

    def to_decision(self, incident: dict, selected: dict, rank: int) -> CognitiveDecision:
        decision_id = f"CD-DEC-{uuid.uuid4().hex[:8]}"
        return CognitiveDecision(
            decision_id=decision_id,
            decision_type="recovery",
            decision_label=f"Recovery for {incident.get('incident_id', 'unknown')}: {selected.get('name', 'unknown')}",
            inputs_summary=f"Evaluated {rank + 1} strategies",
            selected_option=selected.get("name", "none"),
            confidence=selected.get("selection_score", 50.0),
            rationale=f"Selected {selected.get('name')} with success_rate={selected.get('success_rate')}",
            lineage_ref=f"{decision_id}-lineage",
        )
