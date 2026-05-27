"""executive/sovereign_command/sovereignty_scorer.py — AI sovereignty scoring engine"""

from __future__ import annotations

import uuid

from executive.sovereign_command.schemas import AISovereigntyScore


class AISovereigntyScorer:
    """Computes composite AI sovereignty score across data, model, inference, and governance dimensions."""

    def score(self, data: dict | None = None) -> dict:
        data = data or {}
        data_sov = data.get("data_sovereignty", 100.0)
        model_sov = data.get("model_sovereignty", 100.0)
        inference_sov = data.get("inference_sovereignty", 100.0)
        governance_sov = data.get("governance_sovereignty", 100.0)

        overall = (data_sov * 0.30 + model_sov * 0.30 + inference_sov * 0.20 + governance_sov * 0.20)
        trajectory = "improving" if overall > 90 else "stable" if overall > 60 else "declining"

        return {
            "data_sovereignty_pct": data_sov,
            "model_sovereignty_pct": model_sov,
            "inference_sovereignty_pct": inference_sov,
            "governance_sovereignty_pct": governance_sov,
            "overall_sovereignty_pct": round(overall, 2),
            "sovereignty_trajectory": trajectory,
        }

    def to_schema(self, result: dict) -> AISovereigntyScore:
        return AISovereigntyScore(
            score_id=f"ESC-AIS-{uuid.uuid4().hex[:8]}",
            data_sovereignty_pct=result.get("data_sovereignty_pct", 100.0),
            model_sovereignty_pct=result.get("model_sovereignty_pct", 100.0),
            inference_sovereignty_pct=result.get("inference_sovereignty_pct", 100.0),
            governance_sovereignty_pct=result.get("governance_sovereignty_pct", 100.0),
            overall_sovereignty_pct=result.get("overall_sovereignty_pct", 100.0),
            sovereignty_trajectory=result.get("sovereignty_trajectory", "stable"),
        )
