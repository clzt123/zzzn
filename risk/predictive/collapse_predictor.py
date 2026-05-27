"""risk/predictive/collapse_predictor — reliability collapse prediction"""

from __future__ import annotations

import uuid

from risk.predictive.schemas import ReliabilityCollapsePrediction


class ReliabilityCollapsePredictor:
    """Predicts reliability collapse using leading indicator analysis."""

    def predict(self, data: dict | None = None) -> dict:
        data = data or {}

        component = data.get("system_component", "unknown")
        error_rate = data.get("error_rate", 0.0)
        latency_p99 = data.get("latency_p99_ms", 100.0)
        error_budget = data.get("error_budget_remaining_pct", 100.0)
        mtbf = data.get("mtbf_hours", 720.0)

        indicators: list[str] = []
        collapse_prob = 0.0

        if error_rate > 5:
            collapse_prob += 25
            indicators.append(f"High error rate: {error_rate}%")
        if latency_p99 > 1000:
            collapse_prob += 20
            indicators.append(f"High latency p99: {latency_p99}ms")
        if error_budget < 20:
            collapse_prob += 30
            indicators.append(f"Low error budget: {error_budget}%")
        if mtbf < 100:
            collapse_prob += 25
            indicators.append(f"Low MTBF: {mtbf}h")

        time_to_collapse = max(1.0, error_budget / max(error_rate, 0.01))

        preventions = [
            f"Reduce error rate for {component}",
            "Increase error budget allocation",
            "Implement circuit breaker pattern",
            "Cross-train on-call team for faster response",
        ]

        return {
            "system_component": component,
            "collapse_probability": round(min(100.0, collapse_prob), 2),
            "leading_indicators": indicators,
            "time_to_collapse_hours": round(time_to_collapse, 1),
            "preventive_actions": preventions,
        }

    def to_schema(self, result: dict) -> ReliabilityCollapsePrediction:
        return ReliabilityCollapsePrediction(
            prediction_id=f"RP-COLLAPSE-{uuid.uuid4().hex[:8]}",
            system_component=result["system_component"],
            collapse_probability=result["collapse_probability"],
            leading_indicators=result["leading_indicators"],
            time_to_collapse_hours=result["time_to_collapse_hours"],
            preventive_actions=result["preventive_actions"],
        )
